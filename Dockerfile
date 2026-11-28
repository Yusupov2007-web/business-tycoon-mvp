# Render va boshqa Docker platformalari uchun yagona image:
# frontend quriladi, backend esa API + WebSocket + SPA ni bitta portdan xizmat qiladi.

FROM node:20-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
ARG VITE_DEV_USER_ID=1001
ENV VITE_DEV_USER_ID=$VITE_DEV_USER_ID
RUN npm run build

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEV_MODE=true \
    DEBUG=false \
    ENVIRONMENT=development \
    CORS_ORIGINS=* \
    DB_URL_OVERRIDE=sqlite+aiosqlite:///./tycoon.db \
    VITE_DEV_USER_ID=1001 \
    TICK_SECONDS=30

WORKDIR /app
COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ ./backend/
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

WORKDIR /app/backend
EXPOSE 8000

# Render PORT environment o'zgaruvchisini beradi.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
