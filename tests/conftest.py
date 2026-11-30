import pytest


# Runs before every test: turns real Langfuse tracing off, so tests never send
# anything to the internet. A test that wants tracing hands in its own fake tracer.
@pytest.fixture(autouse=True)
def no_real_tracing(monkeypatch):
    monkeypatch.setattr("app.tracing.get_tracer", lambda: None)
