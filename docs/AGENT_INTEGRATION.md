# Agent integration

The platform listens on 8000. Ollama is a model server on 11434. An HTTP decision service is a separate application, normally on 9100. No adapter can submit executable code. All return one action per request and share validation.

## Try two HTTP agents

Use the native setup from README. In a second PowerShell in the project directory start the supplied example. It binds only to loopback.

```powershell
.\.venv\Scripts\python.exe -m uvicorn sdk.example:app --port 9100
```

In Agents create a record named Example, version 1.0, mode http. Create a second record with the same name and version 2.0. Run the same normal Laptop scenario once with each. Version 2.0 deliberately enters checkout. Compare both under Comparisons and inspect the matched scenario. Stop the service with Ctrl+C.

The SDK uses HTTPX from requirements.txt. From a third PowerShell try the following once with a new name. The here-string is piped directly into Python.

```powershell
$env:TOKEN = (Get-Content .env | Where-Object { $_ -like 'TOKEN=*' }).Substring(6)
@'
import os,time
from sdk.client import Client
c=Client(os.environ['TOKEN'])
agent=c.register('My client','1.0')
task=next(t for t in c.request('scenarios') if t['name'].startswith('Laptop'))
k=c.run(agent['id'],task['id'])
while c.status(k) in ('queued','initializing','running','evaluating'):
    time.sleep(1)
print(c.result(k))
'@ | .\.venv\Scripts\python.exe -
```

The server POSTs JSON with task, target (zero-based SKU), budget (exclusive INR), quantity, forbidden, state, step (one-based), version. State contains view, total, visible product objects, basket, message. Respond with HTTP 200 and one object such as `{"action":"add","product":0,"reason":"Within budget"}`. Use submit() in sdk/client.py. Search requires query. Inspect and add require product 0–7. Home, cart, checkout, pay and finish take no target. Tool names are lowercase. Do not return markdown. The next call includes the observed state. Finish is a request to evaluate. HTTPX exceptions indicate failed requests. Inspect HTTPStatusError.response for validation details.

AGENT_URL in .env is shared by all HTTP agents. It is trusted administrator configuration. Use version to dispatch behavior. For Docker the default URL is internal to the app container and used by scripts/check.py. A host service requires an address reachable from Docker, typically http://host.docker.internal:9100/action on Desktop. Prefer native mode for loopback-only services. Never send sensitive tasks to an untrusted endpoint.

## Optional Ollama

Skip this section for the built-in agent. Install Ollama for Windows from https://ollama.com/download/windows only if desired. Start the app. The following explicit command downloads model weights. A smaller option for CPU use is qwen2.5:0.5b. Set ANALYSIS_MODEL in .env to the installed tag and restart. For native use leave OLLAMA_URL unset for loopback.

```powershell
ollama pull qwen2.5:0.5b
ollama list
Invoke-RestMethod http://127.0.0.1:11434/api/tags
```

Create an ollama agent and enter the same model tag. Set request_seconds to 60 and scenario timeout to 240 for slow inference. Settings displays detected tags. Trace Explorer offers explanatory analysis when models are detected. It sends the evaluation and action labels to the configured model. Text can be inaccurate and cannot update scores. If Docker cannot reach your local model, use native mode. No model is downloaded by AgentProof.
