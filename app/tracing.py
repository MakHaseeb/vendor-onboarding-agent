# Step 9: records each run as a timeline in Langfuse. Only small, masked summaries
# are sent, never the PDFs. If Langfuse is off or fails, the agent carries on.
from contextlib import contextmanager

import os

from dotenv import load_dotenv

from app.masking import mask_data

load_dotenv()

_client = None
_tried = False


# Langfuse's own safety net: it calls this on everything before sending it.
def _langfuse_mask(*, data, **kwargs):
    return mask_data(data)


# Connects to Langfuse, or returns None when the keys are not in .env (tracing off).
def _build_client():
    if not (os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY")):
        return None
    try:
        from langfuse import Langfuse
        return Langfuse(mask=_langfuse_mask)
    except Exception:
        return None


# Gives out the Langfuse connection, built once and reused.
def get_tracer():
    global _client, _tried
    if not _tried:
        _client = _build_client()
        _tried = True
    return _client


# Sends anything still waiting to Langfuse. Short scripts call this before they end.
def flush() -> None:
    client = get_tracer()
    if client is not None:
        try:
            client.flush()
        except Exception:
            pass


# What a step gets to write into: it saves a masked summary, and never raises.
class _Step:
    def __init__(self, span):
        self.span = span

    # Stores the step's result (already masked) on the timeline.
    def set(self, output) -> None:
        try:
            self.span.update(output=mask_data(output))
        except Exception:
            pass


# Used when tracing is off or broken: accepts the summary and throws it away.
class _NoStep:
    def set(self, output) -> None:
        pass


# Records one step on the timeline: "with step('rules') as record: ... record.set(...)".
# Steps started inside another step are nested under it. Tracing problems are ignored.
@contextmanager
def step(name: str, **input_summary):
    client = get_tracer()
    manager = None
    if client is not None:
        try:
            manager = client.start_as_current_observation(
                name=name, as_type="span", input=mask_data(input_summary) or None)
            span = manager.__enter__()
        except Exception:
            manager = None

    if manager is None:
        yield _NoStep()
        return

    try:
        yield _Step(span)
    except BaseException as error:
        try:
            manager.__exit__(type(error), error, error.__traceback__)
        except Exception:
            pass
        raise
    else:
        try:
            manager.__exit__(None, None, None)
        except Exception:
            pass
