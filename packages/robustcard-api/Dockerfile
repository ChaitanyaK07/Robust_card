# Build from the REPO ROOT so we can copy both packages:
#   docker build -f packages/robustcard-api/Dockerfile .
FROM python:3.11-slim

WORKDIR /app

# Install core (sibling package)
COPY packages/robustcard-core /core
RUN pip install --no-cache-dir -e /core

# Install API
COPY packages/robustcard-api/pyproject.toml ./
COPY packages/robustcard-api/robustcard_api ./robustcard_api
RUN pip install --no-cache-dir -e .

EXPOSE 8000
CMD ["uvicorn", "robustcard_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
