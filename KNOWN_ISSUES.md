# Known issues and limits

- Single local operator. Anyone with the token controls the workspace. The app has no tenant isolation, shared-team roles or global rate limiter. Do not publish it.
- Run one Uvicorn process. The serial queue is in memory. A restart marks incomplete rows as errors. There is no retry of interrupted jobs. Cancellation is checked between actions. Blocking browser operations, HTTP timeouts and cleanup may delay termination. A queued cancellation is consumed when its turn arrives.
- Rules follow structured SKU, category, quantity and price fields. Editing prose alone does not change expected state. The initial cart is empty. The grader targets cart tasks. Payment is synthetic. Deliberate behavior overrides apply to rules only. The site supports a fixed set of faults, without an arbitrary environment builder.
- Versions are separate agent records. Reusing an edited ID blends its history. Create a new version for each benchmark. A scenario belongs to one suite. Comparing changed scenarios by ID can be misleading.
- The API shares a single configured HTTP endpoint across registrations. Only trusted operators should configure it. Ollama is optional and unverified here. A detected server may lack the configured analysis model.
- History requests load all records and results. Some response types are generic dictionaries. Artifact retention is manual. The audit log covers configuration edits only. There is no per-action retry for cart mutations.
- The dashboard uses custom components and a shared run detail screen. It offers step screenshots rather than video. CSV contains per-execution data. The static build may warn about chunk size. The script uses the clipboard for login.
- Docker Desktop, Windows PowerShell, Python 3.11, bundled Playwright downloads, Node 26, GitHub Actions and live Ollama require separate verification. If container storage is read-only for the runner, grant the project folder write access in Docker Desktop or use native mode.
