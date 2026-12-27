import argparse
import json
from pathlib import Path
from statistics import mean


class HistoryAnalyzer:

    def __init__(self, metrics_dir="data/metrics"):
        self.metrics_dir = Path(metrics_dir)

    def load_snapshots(self, limit=20):

        snapshots = []

        for filepath in self.metrics_dir.glob("*.json"):
            try:
                with filepath.open() as file:
                    snapshot = json.load(file)

                if snapshot.get("inventory", {}).get("nodes"):
                    snapshots.append(snapshot)

            except (OSError, json.JSONDecodeError) as error:
                print(f"[HISTORY] Skipping {filepath}: {error}")

        snapshots.sort(key=lambda item: item["timestamp"])

        return snapshots[-limit:]

    @staticmethod
    def percentage(used, total):

        if used is None or not total:
            return None

        return used / total * 100

    def analyse(self, snapshots):

        if not snapshots:
            print("[HISTORY] No valid snapshots found.")
            return

        node_metrics = {
            "CPU": [],
            "Memory": [],
            "Disk": []
        }

        vm_metrics = {}

        for snapshot in snapshots:

            for node in snapshot["inventory"]["nodes"]:

                node_metrics["CPU"].append(
                    node.get("cpu_usage", 0) * 100
                )

                memory = self.percentage(
                    node.get("memory_used"),
                    node.get("memory_total")
                )

                rootfs = node.get("rootfs") or {}

                disk = self.percentage(
                    rootfs.get("used"),
                    rootfs.get("total")
                )

                if memory is not None:
                    node_metrics["Memory"].append(memory)

                if disk is not None:
                    node_metrics["Disk"].append(disk)

            for vm in snapshot["inventory"]["vms"]:

                if vm.get("status") != "running":
                    continue

                name = vm.get("name", str(vm.get("vmid")))

                if name not in vm_metrics:
                    vm_metrics[name] = {
                        "cpu": [],
                        "memory": []
                    }

                cpu = vm.get("cpu_usage")

                if cpu is not None:
                    vm_metrics[name]["cpu"].append(cpu * 100)

                memory = self.percentage(
                    vm.get("memory_used"),
                    vm.get("memory_total")
                )

                if memory is not None:
                    vm_metrics[name]["memory"].append(memory)

        first = snapshots[0]
        last = snapshots[-1]

        print("\n" + "=" * 65)
        print("             AGENTICOPS HISTORICAL ANALYSIS")
        print("=" * 65)

        print(f"\nSnapshots analysed: {len(snapshots)}")
        print(f"First snapshot: {first['timestamp']}")
        print(f"Latest snapshot: {last['timestamp']}")

        print("\nHOST RESOURCE TRENDS")
        print("-" * 65)

        for metric, values in node_metrics.items():

            if not values:
                continue

            change = values[-1] - values[0]

            print(f"\n{metric}")
            print(f"  Average: {mean(values):.2f}%")
            print(f"  Minimum: {min(values):.2f}%")
            print(f"  Maximum: {max(values):.2f}%")
            print(f"  First:   {values[0]:.2f}%")
            print(f"  Latest:  {values[-1]:.2f}%")
            print(f"  Change:  {change:+.2f} percentage points")

        print("\nVIRTUAL MACHINE PERFORMANCE")
        print("-" * 65)

        if not vm_metrics:
            print("No running VMs found in the selected snapshots.")

        for name, metrics in vm_metrics.items():

            print(f"\n{name}")

            for metric, values in metrics.items():

                if not values:
                    continue

                print(
                    f"  {metric.upper():<8}"
                    f"Average: {mean(values):.2f}% | "
                    f"Min: {min(values):.2f}% | "
                    f"Max: {max(values):.2f}%"
                )

        latest_vms = last["inventory"]["vms"]

        running = sum(
            vm.get("status") == "running"
            for vm in latest_vms
        )

        stopped = sum(
            vm.get("status") == "stopped"
            for vm in latest_vms
        )

        print("\nVM INVENTORY")
        print("-" * 65)
        print(f"Total VMs:   {len(latest_vms)}")
        print(f"Running:     {running}")
        print(f"Stopped:     {stopped}")

        print("\n" + "=" * 65)


def main():

    parser = argparse.ArgumentParser(
        description="AgenticOps historical metrics analysis"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Number of recent snapshots to analyse"
    )

    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be at least 1")

    analyzer = HistoryAnalyzer()
    snapshots = analyzer.load_snapshots(args.limit)
    analyzer.analyse(snapshots)


if __name__ == "__main__":
    main()
