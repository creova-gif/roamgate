FROM python:3.12-slim
WORKDIR /app
COPY src ./src
COPY demo ./demo
COPY site ./site
ENV PYTHONPATH=/app/src
EXPOSE 8080
CMD ["python3", "-m", "roamgate.server", "--host", "0.0.0.0", "--port", "8080"]
