# Architecture

React Router selects hash routes. TanStack Query caches Axios responses. FastAPI serves the Vite build and static demo shop on the same origin. The shop has no access to a dashboard session in the worker's new browser context. SQLAlchemy Core talks to PostgreSQL via psycopg. Docker Compose runs two services to minimize memory and network setup.

A request creates a batch, immutable configuration snapshots and queued records in one transaction. After commit a single background thread processes each ID. The queue is in memory. Use one Uvicorn process. The worker launches Chromium, limits requests to the internal shop and starts Playwright tracing. Rules, HTTP and Ollama decisions are validated by Action. Only known selectors are clickable. Every completed step is committed separately with state, URL, duration and optional screenshot. WebSocket status and step-count changes trigger client refresh. Polling covers disconnects.

The worker closes the browser and scores observed evidence. The final transaction stores the result, terminal status, timing and event. Each run transitions through queued, initializing, running and evaluating when possible. Terminal states are passed, failed, cancelled, timed_out and error. On restart unfinished rows are marked error. Committed steps survive. No automatic replay occurs.

To extend the shop, change demo-shop/index.html, contracts.py, rules() and tests together. To add a decision provider extend Agent.mode and decide() while preserving the same Action contract. Keep browser access and scoring inside the platform.
