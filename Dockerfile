FROM python:3.13-slim
ENV PYTHONDONTWRITEBITECODE=1 \
PYTHONDONTBUFFERED=1
WORKDIR /app
RUN apt-get update && apt-get install -y curl
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
COPY backend/requirements.txt .
RUN uv pip install -r requirements.txt --system
COPY backend/ .
EXPOSE 8000
# CMD ["./entrypoint.sh"]