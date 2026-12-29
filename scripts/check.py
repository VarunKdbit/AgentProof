import subprocess, sys, time, os

if (
    os.getenv("AGENT_URL", "http://127.0.0.1:9100/action")
    != "http://127.0.0.1:9100/action"
):
    sys.exit("Restore default AGENT_URL for the HTTP fixture")
python = sys.executable
fixture = subprocess.Popen(
    [python, "-m", "uvicorn", "sdk.example:app", "--port", "9100"]
)
try:
    time.sleep(2)
    if fixture.poll() is not None:
        sys.exit("Example failed to start")
    sys.exit(subprocess.call([python, "-m", "pytest", "-q", "-p", "no:cacheprovider"]))
finally:
    fixture.terminate()
    fixture.wait()
