import httpx


class Client:
    def __init__(self, token, base="http://127.0.0.1:8000/api/v1/"):
        self.api = httpx.Client(
            base_url=base, headers={"Authorization": "Bearer " + token}, trust_env=False
        )

    def request(self, path, body=None):
        r = self.api.get(path) if body is None else self.api.post(path, json=body)
        return r.raise_for_status().json()

    def register(self, name, version):
        return self.request("agents", dict(name=name, version=version, mode="http"))

    def run(self, agent, scenario):
        return self.request("executions", dict(agent=agent, scenario=scenario))["ids"][
            0
        ]

    def status(self, key):
        return self.request("executions/" + key)["status"]

    def result(self, key):
        return self.request("executions/" + key + "/results")


def submit(action, **parameters):
    return dict(action=action, **parameters)
