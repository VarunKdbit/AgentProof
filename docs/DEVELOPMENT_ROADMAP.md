# Next milestones

1. Repeat README on Windows with Docker Desktop and native Python 3.11. Check volume writes, token login, tests and a full restart. Capture installed versions and attach results to TEST_REPORT.md.
2. Validate optional decisions on a small local model. Test unavailable, malformed and slow model responses. Keep model results separate from deterministic scores.
3. Add server pagination, aggregate benchmark CSV and immutable scenario revisions. Compare only equal task versions. Add disk retention and backup checks.
4. Move jobs to leased workers with enforced deadlines before increasing concurrency. Add user roles, request quotas and external endpoint isolation before considering shared access.

BUILD_STATUS.md records current scope. Run tests after each change and preserve the negative checkout case.
