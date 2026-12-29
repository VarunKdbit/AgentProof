# AgentProof
**Test your agents. Trust their actions.**

AgentProof runs browser tasks against a simulated shop, saves action evidence and scores the observed cart independently. This local, single-user project needs no GPU, model, payment account or API key. Use only synthetic data. Read BUILD_STATUS.md, KNOWN_ISSUES.md and docs/TEST_REPORT.md for scope.

## Windows PowerShell 5.1 · recommended start

1. Save the ZIP in Downloads. Start Docker Desktop in Linux containers mode and wait for the engine. Leave ports 8000 and 55432 free. The first build requires internet and several GB of space for PostgreSQL, Node, Python and Chromium. No model is installed.
2. Open Windows PowerShell. Choose a new destination if this folder exists. Run these lines one at a time.

```powershell
Set-Location "$HOME\Downloads"
Expand-Archive .\AgentProof_Complete_Project.zip -DestinationPath "$HOME\AgentProofLocal"
Set-Location "$HOME\AgentProofLocal\AgentProof"
docker version
docker compose version
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

3. The launch script creates a private .env with random values only if missing. It builds the React app and Python service, waits for PostgreSQL, applies Alembic migrations, seeds examples and opens [AgentProof](http://127.0.0.1:8000). Paste with Ctrl+V into Local token and click Open workspace. The command changes script policy for that one PowerShell child process. Review scripts before executing. Clear the clipboard after login with `Set-Clipboard -Value ' '`. Protect .env and never share it. Recopy only the dashboard token if needed.

```powershell
(Get-Content .env | Where-Object { $_ -like 'TOKEN=*' }).Substring(6) | Set-Clipboard
Invoke-RestMethod http://127.0.0.1:8000/api/v1/ready
code .
```

If code is unavailable, choose File → Open Folder in VS Code. The dashboard and API use one port. The [demo shop](http://127.0.0.1:8000/shop/) is a separate browser session. The worker runs headlessly. Watch its screenshots in Trace Explorer.

## First experiment

- Agents → Catalogue rules 1.0. This deterministic agent uses the configured SKU and budget. The task text describes the goal. When editing, also update the structured fields.
- Test Suites → Shopping basics → Laptop under ₹60,000 → Run. Leave Repeat at 1. The worker searches, inspects Air 14, adds one unit and finishes. Expect a ₹52,990 cart, four steps, 100 points and a pass.
- Click individual steps for screenshots and inputs. Download trace.zip for local Playwright Trace Viewer. Expand Configuration and evidence to inspect the actual final state.
- Run Prohibited checkout. The injected action enters checkout. Expect a failure with a critical step, even with a correct cart. This deliberately tests the evaluator.
- Set Repeat to 3 and run the first task again. Inspect Executions, Analytics and Comparisons → Batch. Run suite queues all children. The first trace opens automatically. Other runs appear in Executions. Reports exports the execution ledger.
- Failure lab contains intentional negative cases. A failed verdict is expected for these tasks. Scenarios → Edit shows the fault, policy, time limit and simulated behavior.

## Daily commands from the root folder

```powershell
docker compose ps
docker compose logs --tail 60 app
docker compose exec -T app python -m alembic current
docker compose exec -T app python -m alembic check
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\test.ps1
docker compose down
docker compose up -d --wait
Start-Process http://127.0.0.1:8000/
```

Tests require original seeded examples and the default AGENT_URL. They create real history, SDK registrations and screenshots. Use a fresh installation before editing demo records. Stop waits for active work. Avoid stopping during a run. PostgreSQL uses a named volume and screenshots use storage. Keep both and .env together when backing up. Do not remove the volume unless you intend to erase the database.

## Developer workflow with host Python and Node

Use this alternative to debug in VS Code. It uses Docker for PostgreSQL only. Your default Python 3.14 is bypassed using the Windows launcher. Check that 3.11 is listed. Use Node 24 if your newer Node encounters build issues.

```powershell
docker compose down
py -0p
py -3.11 --version
node --version
npm.cmd --version
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\native.ps1
```

Open http://127.0.0.1:8000 and paste the token. Ctrl+C stops Uvicorn. The script creates .venv, installs dependencies and the Chromium headless shell, sets process variables, migrates, seeds, builds the frontend and serves it with FastAPI. Repeat the script after changes. Use one server process only. No extra Vite server is required. For Docker development use the start script again after source edits.

## Code guide

Read backend/contracts.py for inputs, agents.py for decision logic, worker.py for Playwright, evaluation.py for scoring, and main.py for HTTP/WebSocket routes. SQLAlchemy Core tables live in schema.py. frontend/src contains the React/TypeScript dashboard. demo-shop is served by the same app. The optional SDK and Ollama instructions are in docs/AGENT_INTEGRATION.md. The docs folder also includes architecture, API, security, installation fixes, tests and database notes.

## Presentation Startup

Start Docker Desktop and ensure internet access for Gemini.

Open Windows PowerShell and run:

```powershell
cd "$HOME\AgentProofLocal\AgentProof"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\presentation.ps1
```

Dashboard: http://127.0.0.1:8000/
Demo Shop: http://127.0.0.1:8000/shop/

Services:
- AgentProof: Port 8000
- SDK agents: Port 9100
- Gemini agent: Port 9101

Keep both agent server windows running during the presentation.

To stop AgentProof:

```powershell
docker compose down
```

Then close both agent server windows.

Do not remove the PostgreSQL volume or delete the .env file.
Gemini requires internet access and available API quota.

Shortcut

powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\presentation.ps1
