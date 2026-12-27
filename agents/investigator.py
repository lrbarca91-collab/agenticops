import json
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent
METRICS_DIR = BASE_DIR / "data" / "metrics"


def latest_snapshot():
    files = sorted(METRICS_DIR.glob("*.json"))

    if not files:
        raise FileNotFoundError("No metrics snapshots found.")

    with files[-1].open() as file:
        return json.load(file)


def investigate(snapshot):
    findings = []

    inventory = snapshot.get("inventory", {})
    nodes = inventory.get("nodes", [])
    vms = inventory.get("vms", [])
    alerts = snapshot.get("alerts", [])

    # Investigate Proxmox hosts
    for node in nodes:
        name = node.get("name", "Unknown host")

        if node.get("status") != "online":
            findings.append({
                "severity": "CRITICAL",
                "resource": name,
                "issue": "Host is not online",
                "evidence": f"Host status: {node.get('status')}",
                "recommendation": "Investigate host availability and Proxmox connectivity."
            })
            continue

        cpu = (node.get("cpu_usage") or 0) * 100

        if cpu >= 80:
            findings.append({
                "severity": "WARNING",
                "resource": name,
                "issue": "High host CPU usage",
                "evidence": f"CPU usage: {cpu:.2f}%",
                "recommendation": "Identify processes or VMs consuming excessive CPU."
            })

        memory_total = node.get("memory_total") or 0
        memory_used = node.get("memory_used") or 0

        if memory_total:
            memory = memory_used / memory_total * 100

            if memory >= 85:
                findings.append({
                    "severity": "WARNING",
                    "resource": name,
                    "issue": "High host memory usage",
                    "evidence": f"Memory usage: {memory:.2f}%",
                    "recommendation": "Investigate memory consumption and available capacity."
                })

        rootfs = node.get("rootfs") or {}
        disk_total = rootfs.get("total") or 0
        disk_used = rootfs.get("used") or 0

        if disk_total:
            disk = disk_used / disk_total * 100

            if disk >= 85:
                findings.append({
                    "severity": "WARNING",
                    "resource": name,
                    "issue": "High root filesystem usage",
                    "evidence": f"Disk usage: {disk:.2f}%",
                    "recommendation": "Investigate large files, logs and storage consumption."
                })

    # Investigate virtual machines
    running = 0
    stopped = 0

    for vm in vms:
        name = vm.get("name", f"VM {vm.get('vmid', 'unknown')}")

        if vm.get("status") != "running":
            stopped += 1
            continue

        running += 1

        memory_total = vm.get("memory_total") or 0
        memory_used = vm.get("memory_used") or 0

        if memory_total:
            memory = memory_used / memory_total * 100

            if memory >= 95:
                severity = "CRITICAL"
            elif memory >= 85:
                severity = "WARNING"
            else:
                continue

            findings.append({
                "severity": severity,
                "resource": name,
                "issue": "High VM memory usage",
                "evidence": f"Memory usage: {memory:.2f}%",
                "recommendation": "Investigate guest memory consumption and possible memory pressure."
            })

    # Include existing monitoring alerts
    for alert in alerts:
        findings.append({
            "severity": alert.get("severity", "WARNING"),
            "resource": alert.get("resource", "Unknown"),
            "issue": alert.get("message", "Existing monitoring alert"),
            "evidence": "Reported by the monitoring alert engine.",
            "recommendation": "Investigate the underlying monitoring alert."
        })

    severity_order = {"CRITICAL": 0, "WARNING": 1, "INFO": 2}
    findings.sort(key=lambda item: severity_order.get(item["severity"], 3))

    return {
        "investigated_at": datetime.now(timezone.utc).isoformat(),
        "snapshot_timestamp": snapshot.get("timestamp"),
        "summary": {
            "hosts": len(nodes),
            "total_vms": len(vms),
            "running_vms": running,
            "stopped_vms": stopped,
            "findings": len(findings),
            "critical": sum(f["severity"] == "CRITICAL" for f in findings),
            "warnings": sum(f["severity"] == "WARNING" for f in findings)
        },
        "status": "ISSUES_FOUND" if findings else "HEALTHY",
        "findings": findings,
        "limitations": [
            "Investigation is based on the latest metrics snapshot.",
            "Stopped VMs are excluded from live resource utilisation checks.",
            "No infrastructure changes or remediation actions are performed."
        ]
    }


def main():
    snapshot = latest_snapshot()
    report = investigate(snapshot)

    print("\n========== AGENTICOPS INVESTIGATION ==========\n")
    print(json.dumps(report, indent=2))
    print("\n==============================================\n")


if __name__ == "__main__":
    main()
