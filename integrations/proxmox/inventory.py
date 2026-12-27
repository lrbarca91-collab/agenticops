class ProxmoxInventory:

    def __init__(self, client):
        self.client = client

    def get_inventory(self):

        nodes = self.client.get_nodes()
        resources = self.client.get_cluster_resources()

        inventory = {
            "nodes": [],
            "vms": []
        }

        # Collect node-level metrics
        for node in nodes:
            name = node["node"]
            status = self.client.get_node_status(name)

            inventory["nodes"].append({
                "name": name,
                "status": node.get("status"),
                "cpu_usage": status.get("cpu"),
                "cpu_cores": status.get("cpuinfo", {}).get("cpus"),
                "memory_used": status.get("memory", {}).get("used"),
                "memory_total": status.get("memory", {}).get("total"),
                "uptime": status.get("uptime"),
                "load_average": status.get("loadavg"),
                "rootfs": status.get("rootfs")
            })

        # Collect VM and container information
        for vm in resources:

            node = vm.get("node")
            vmid = vm.get("vmid")
            vm_type = vm.get("type")

            details = {}

            if vm.get("status") == "running":
                details = self.client.get_vm_status(
                    node,
                    vmid,
                    vm_type
                )

            inventory["vms"].append({
                "vmid": vmid,
                "name": vm.get("name"),
                "node": node,
                "type": vm_type,
                "status": vm.get("status"),
                "cpu_usage": details.get("cpu", vm.get("cpu")),
                "memory_used": details.get("mem", vm.get("mem")),
                "memory_total": details.get("maxmem", vm.get("maxmem")),
                "disk_read": details.get("diskread"),
                "disk_write": details.get("diskwrite"),
                "network_in": details.get("netin"),
                "network_out": details.get("netout"),
                "uptime": details.get("uptime")
            })

        return inventory
