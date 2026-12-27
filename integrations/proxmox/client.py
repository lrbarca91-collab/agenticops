import os
import httpx
from dotenv import load_dotenv

load_dotenv()


class ProxmoxClient:
    def __init__(self):
        host = os.environ["PROXMOX_HOST"]
        port = os.getenv("PROXMOX_PORT", "8006")

        self.base_url = f"https://{host}:{port}/api2/json"

        user = os.environ["PROXMOX_USER"]
        token_id = os.environ["PROXMOX_TOKEN_ID"]
        token_secret = os.environ["PROXMOX_TOKEN_SECRET"]

        self.headers = {
            "Authorization": (
                f"PVEAPIToken={user}!{token_id}={token_secret}"
            )
        }

        self.http = httpx.Client(
            base_url=self.base_url,
            headers=self.headers,
            verify=False,
            timeout=20.0,
        )

    def get(self, endpoint, params=None):
        response = self.http.get(
            endpoint,
            params=params
        )

        response.raise_for_status()

        result = response.json()

        return result.get("data")

    def test_connection(self):
        return self.get("/version")

    def get_nodes(self):
        return self.get("/nodes")

    def get_cluster_resources(self):
        return self.get(
            "/cluster/resources",
            params={"type": "vm"}
        )

    def get_node_status(self, node):
        return self.get(f"/nodes/{node}/status")

    def get_vm_status(self, node, vmid, vm_type="qemu"):
        return self.get(
            f"/nodes/{node}/{vm_type}/{vmid}/status/current"
        )

    def close(self):
        self.http.close()
