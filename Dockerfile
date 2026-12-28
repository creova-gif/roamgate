FROM python:3.12-slim
WORKDIR /app
COPY src ./src
COPY demo ./demo
ENV PYTHONPATH=/app/src
CMD ["python3", "-m", "http.server", "8080", "--directory", "demo"]
