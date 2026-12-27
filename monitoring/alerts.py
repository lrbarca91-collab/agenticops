class AlertEngine:

    def __init__(
        self,
        cpu_threshold=80,
        memory_threshold=85,
        disk_threshold=85
    ):
        self.cpu_threshold = cpu_threshold
        self.memory_threshold = memory_threshold
        self.disk_threshold = disk_threshold

    def evaluate(self, inventory):

        alerts = []

        for node in inventory["nodes"]:

            name = node["name"]

            # Check node availability
            if node.get("status") != "online":
                alerts.append({
                    "severity": "CRITICAL",
                    "resource": name,
                    "metric": "status",
                    "message": f"Node {name} is not online"
                })
                continue

            # Check CPU usage (Proxmox returns a fraction)
            cpu = node.get("cpu_usage")

            if cpu is not None:
                cpu_percent = cpu * 100

                if cpu_percent >= self.cpu_threshold:
                    alerts.append({
                        "severity": "WARNING",
                        "resource": name,
                        "metric": "cpu",
                        "value": round(cpu_percent, 2),
                        "message": (
                            f"Node CPU usage is {cpu_percent:.2f}%"
                        )
                    })

            # Check memory usage
            memory_used = node.get("memory_used")
            memory_total = node.get("memory_total")

            if memory_used is not None and memory_total:
                memory_percent = memory_used / memory_total * 100

                if memory_percent >= self.memory_threshold:
                    alerts.append({
                        "severity": "WARNING",
                        "resource": name,
                        "metric": "memory",
                        "value": round(memory_percent, 2),
                        "message": (
                            f"Node memory usage is "
                            f"{memory_percent:.2f}%"
                        )
                    })

            # Check root filesystem usage
            rootfs = node.get("rootfs") or {}
            disk_used = rootfs.get("used")
            disk_total = rootfs.get("total")

            if disk_used is not None and disk_total:
                disk_percent = disk_used / disk_total * 100

                if disk_percent >= self.disk_threshold:
                    alerts.append({
                        "severity": "WARNING",
                        "resource": name,
                        "metric": "disk",
                        "value": round(disk_percent, 2),
                        "message": (
                            f"Root filesystem usage is "
                            f"{disk_percent:.2f}%"
                        )
                    })

        return alerts
