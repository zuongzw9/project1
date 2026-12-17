FROM node:22-alpine AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN --mount=type=secret,id=trust if [ -f /run/secrets/trust ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/trust; fi; npm ci --no-audit --no-fund
COPY frontend/index.html frontend/*.config.* frontend/tsconfig*.json ./
COPY frontend/src ./src
RUN --mount=type=secret,id=trust if [ -f /run/secrets/trust ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/trust; fi; npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend_api/requirements.txt .
RUN --mount=type=secret,id=trust if [ -f /run/secrets/trust ]; then export PIP_CERT=/run/secrets/trust; fi; pip install --no-cache-dir -r requirements.txt
COPY --chown=10001:10001 backend_api/app ./app
COPY --chown=10001:10001 backend_api/main.py .
COPY --from=ui --chown=10001:10001 /ui/dist /ui
ENV PORTAL_STATIC=/ui LIVE_MONITOR=1 PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8000"]
