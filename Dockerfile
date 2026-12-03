# Stage 1: Build Frontend Vue 3 + Vite
FROM node:20-alpine AS frontend-builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY index.html vite.config.* tailwind.config.* postcss.config.* ./
COPY public ./public
COPY src ./src
RUN npm run build

# Stage 2: Backend FastAPI + Serve dist/
FROM python:3.12-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend ./backend
COPY --from=frontend-builder /app/dist ./dist

RUN mkdir -p /app/backend/static/image_cache /app/backend/backups \
    && chmod -R 777 /app/backend/static /app/backend/backups

WORKDIR /app/backend
EXPOSE 7860

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-7860}"]
