# syntax=docker/dockerfile:1
# Multi-stage build. docker-compose selects a target per service:
#   backend  -> FastAPI app (Python)
#   frontend -> static React build served by nginx, proxying /api to the backend

# ---------- Backend ----------
FROM python:3.12-slim-bookworm AS backend
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /srv

# Install deps first so this layer is cached unless requirements.txt changes
COPY src/backend/requirements.txt ./requirements.txt
RUN pip install -r requirements.txt

COPY src/backend/app ./app
COPY sample_data ./sample_data

# Run as a non-root user; /srv/data holds the SQLite file (mounted as a volume)
RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /srv/data && chown -R appuser /srv
USER appuser

ENV DATABASE_URL=sqlite:////srv/data/voiceguard.db
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/health').status==200 else 1)"
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# ---------- Frontend build ----------
FROM node:22-alpine AS frontend-build
WORKDIR /build
COPY src/frontend/package.json src/frontend/package-lock.json ./
RUN npm ci --no-fund --no-audit
COPY src/frontend ./
RUN npm run build

# ---------- Frontend runtime ----------
FROM nginx:1.27-alpine AS frontend
COPY src/frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=frontend-build /build/dist /usr/share/nginx/html
EXPOSE 80
