# Step 13: the recipe for the box (image) that holds our app.
# Secrets are NOT in here. They are given to the box when it starts.

# Start from a small official Python 3.12 image
FROM python:3.12-slim

WORKDIR /app

# Install our libraries first. This layer is reused when only our code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download the free embedding model now, so it is inside the image
# and the app does not download 80 MB every time it wakes up.
RUN python -c "from chromadb.utils.embedding_functions import DefaultEmbeddingFunction; DefaultEmbeddingFunction()(['warm up'])"

# Copy in only what the app needs to run: the code and the policy text
COPY app/ app/
COPY data/policy/ data/policy/

# Render tells us which port to use in the PORT setting. 8000 is our default.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
