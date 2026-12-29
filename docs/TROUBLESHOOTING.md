# Troubleshooting in Windows PowerShell

- Docker client works but no server appears in docker version. Start Docker Desktop, wait for Linux containers, then retry docker compose ps.
- Address in use. Check `Get-NetTCPConnection -LocalPort 8000,55432 -ErrorAction SilentlyContinue`. Stop the other copy. Keep internal port 8000 because the worker targets it.
- First build fails. Check internet, disk and package registry availability. Run `docker compose logs --tail 80 app db`. Rebuild with the start script. Avoid sharing logs containing environment values.
- Database authentication failed after replacing .env. Restore the original file used to create the volume. Recreating a container keeps the old database password. Check `docker compose exec db pg_isready -U agentproof`.
- Missing demo. Run `docker compose exec app python -m backend.seed`. This fills empty agent or suite tables only. Existing customized suites are preserved.
- Python 3.14 selected. Use `py -3.11 --version` and native.ps1. If the launcher is absent, use the Docker workflow. npm.cmd bypasses npm.ps1 execution policy conflicts.
- Browser missing in native mode. Run `.\.venv\Scripts\python.exe -m playwright install chromium --only-shell`. On permission errors ensure the project storage folder is writable.
- Model offline or slow. Check tags under Settings. Match agent model and ANALYSIS_MODEL to installed tags. Increase both timeouts or choose rules.
- No live updates. Check readiness then reopen the execution. Failed sockets fall back to polling. Blank dashboard after a source edit requires a new frontend build and application restart.
