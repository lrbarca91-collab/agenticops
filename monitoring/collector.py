import json
import time
from datetime import datetime, timezone
from pathlib import Path

from monitoring.alerts import AlertEngine


class MetricsCollector:

    def __init__(self, inventory, interval=30):
        self.inventory = inventory
        self.interval = interval
        self.alert_engine = AlertEngine()

        self.output_dir = Path("data/metrics")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def collect(self):

        timestamp = datetime.now(timezone.utc)

        inventory_data = self.inventory.get_inventory()
        alerts = self.alert_engine.evaluate(inventory_data)

        snapshot = {
            "timestamp": timestamp.isoformat(),
            "inventory": inventory_data,
            "alerts": alerts
        }

        filename = timestamp.strftime("%Y%m%d_%H%M%S") + ".json"
        filepath = self.output_dir / filename

        with filepath.open("w") as file:
            json.dump(snapshot, file, indent=4)

        print(f"[COLLECTOR] Snapshot saved: {filepath}")

        if alerts:
            for alert in alerts:
                print(
                    f"[{alert['severity']}] "
                    f"{alert['resource']}: {alert['message']}"
                )
        else:
            print("[ALERT ENGINE] No threshold violations detected.")

        return snapshot

    def run(self):

        print(
            f"[COLLECTOR] Starting metrics collection "
            f"every {self.interval} seconds"
        )

        try:
            while True:
                try:
                    snapshot = self.collect()

                    nodes = snapshot["inventory"]["nodes"]
                    vms = snapshot["inventory"]["vms"]

                    running = sum(
                        vm["status"] == "running" for vm in vms
                    )

                    print(
                        f"[COLLECTOR] Nodes: {len(nodes)} | "
                        f"VMs: {len(vms)} | Running: {running}"
                    )

                except Exception as error:
                    print(f"[COLLECTOR] Collection failed: {error}")

                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\n[COLLECTOR] Monitoring stopped.")
