FROM node:24-bookworm-slim AS ui
WORKDIR /web
COPY frontend/ .
RUN npm ci && npm run build
FROM python:3.12-slim-bookworm
WORKDIR /work
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/browser
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && python -m playwright install --with-deps chromium --only-shell
COPY . .
COPY --from=ui /web/dist frontend/dist
RUN useradd -m runner && mkdir -p storage && chown runner storage
USER runner
CMD ["sh","-c","python -m alembic upgrade head && python -m backend.seed && exec python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000"]
