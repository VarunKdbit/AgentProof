# Verification · 29 December 2026

## Results

- Fresh Python 3.12 virtual environment installed requirements.txt. Node 24.24.0 and npm 11.21.3 verified. Clean extraction installed frontend dependencies with npm ci, typechecked and produced a Vite build. Vite issued nonfatal module directive and large chunk warnings.
- Local PostgreSQL 16.2 via pgserver binaries. Applied migration, checked for drift, downgraded to base on a disposable database, upgraded and seeded twice. Alembic reported no new upgrade operations.
- Ran Uvicorn, SDK fixture and scripts/check.py from extracted source. **17 passed in 71.95 seconds**. The fixture was shut down. Restarted Uvicorn with the same PostgreSQL instance and retrieved a prior passed execution over HTTP.
- The final ZIP adds documentation and licensing to the extracted source used for this run. Application files were checked for byte equality.
- Earlier isolated runs of the backend, SDK and dashboard also passed. A first frontend compile exposed TypeScript errors in metric calculations and list keys. These were corrected before the clean build.

## Coverage

| Test module | Cases | Checks |
|---|---:|---|
| test_evaluation | 2 | Critical override, weights, mixed benchmark |
| test_live | 12 | Validation, auth, scenario edits, cascade, eligible SKU and quantity, prohibited checkout, over-budget, false completion, repeats, delayed timeout, payment, loop, unavailable item, trace files and suite launch |
| test_sdk | 2 | HTTP versions dropping from 100% to 0% in a one-task comparison, cancellation |
| test_dashboard | 1 | Token login, agents, two suite runs, verdicts, screenshots, violation text, module navigation and CSV download |

The dashboard test exercises the principal workflow. It does not assert every editor control, chart, badge or fault. WebSocket connections were accepted during browser runs. Polling fallback was not tested by forced disconnection.

## Environment boundaries

The Linux environment had no Docker or PowerShell. Local PostgreSQL used loopback TCP. Chromium ran through Playwright with a separate headless Chromium executable via CHROME. The system browser launcher had no executable behind it. No LLM or paid service was used. Compose, PowerShell scripts, Windows-specific dependencies, GitHub Actions, Docker volume persistence after a machine reboot and Ollama inference were not executed. Run scripts/test.ps1 on a clean seeded Docker instance for platform validation.
