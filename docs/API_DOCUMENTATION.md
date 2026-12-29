# HTTP contract

Use http://127.0.0.1:8000/docs for interactive Swagger. Authorize using the dashboard token. See openapi.json for request schemas. GET health and ready are public. PATCH accepts a complete replacement body. The ID for evaluations is the execution ID.

```powershell
$base = "http://127.0.0.1:8000/api/v1"
$token = (Get-Content .env | Where-Object { $_ -like 'TOKEN=*' }).Substring(6)
$h = @{Authorization="Bearer $token"}
$a = Invoke-RestMethod "$base/agents" -Headers $h
$t = Invoke-RestMethod "$base/scenarios" -Headers $h
$task = $t | Where-Object { $_.name -like 'Laptop under*' } | Select-Object -First 1
$agent = $a | Where-Object { $_.mode -eq 'rules' } | Select-Object -First 1
$body = @{agent=$agent.id;scenario=$task.id;repeat=1} | ConvertTo-Json
$b = Invoke-RestMethod "$base/executions" -Method Post -Headers $h -Body $body -ContentType "application/json"
Invoke-RestMethod "$base/executions/$($b.ids[0])" -Headers $h
```

Example response shape for launch is `{"batch":"<uuid>","ids":["<uuid>"]}`. Fetch details again until ended is present. Steps include data and number. Result includes passed, score, checks, violations and state. Failures use HTTP status and detail, e.g. 404 `{"detail":"Record missing"}`. Validation uses a 422 detail array. Authentication failure returns 401. Conflicts use 409. The WebSocket at /api/v1/live/{id} takes the token as the first message and emits [status, step count].

## Routes

- GET /api/v1/health
- GET /api/v1/ready
- GET, POST /api/v1/agents
- GET, PATCH, DELETE /api/v1/agents/{id}
- GET, POST /api/v1/test-suites
- GET, PATCH, DELETE /api/v1/test-suites/{id}
- GET, POST /api/v1/scenarios
- GET, PATCH, DELETE /api/v1/scenarios/{id}
- GET /api/v1/agents/{id}/versions
- POST, GET /api/v1/executions
- GET /api/v1/executions/{id}
- GET /api/v1/executions/{id}/traces
- GET /api/v1/executions/{id}/results
- GET /api/v1/evaluations/{id}
- GET /api/v1/evaluations
- POST /api/v1/executions/{id}/cancel
- GET /api/v1/files/{id}/{name}
- GET /api/v1/analytics/overview
- GET /api/v1/analytics/trends
- GET /api/v1/analytics/agents
- POST /api/v1/reports
- GET /api/v1/reports/{id}/download
- GET /api/v1/reports/{id}
- GET /api/v1/settings
- POST /api/v1/executions/{id}/analysis
