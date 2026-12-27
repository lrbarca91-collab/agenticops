import argparse
import json
from pathlib import Path
from statistics import mean, pstdev


class AnomalyDetector:

    def __init__(self, metrics_dir="data/metrics", baseline=5):
        self.metrics_dir = Path(metrics_dir)
        self.baseline = baseline

    def load_snapshots(self):

        snapshots = []

        for filepath in self.metrics_dir.glob("*.json"):
            try:
                with filepath.open() as file:
                    snapshot = json.load(file)

                if snapshot.get("inventory"):
                    snapshots.append(snapshot)

            except (OSError, json.JSONDecodeError):
                continue

        snapshots.sort(key=lambda item: item["timestamp"])
        return snapshots

    @staticmethod
    def percentage(used, total):

        if used is None or not total:
            return None

        return used / total * 100

    def extract_metrics(self, snapshot):

        metrics = {}

        inventory = snapshot["inventory"]

        for node in inventory.get("nodes", []):

            name = node["name"]

            metrics[f"node:{name}:cpu"] = (
                node.get("cpu_usage") * 100
                if node.get("cpu_usage") is not None else None
            )

            metrics[f"node:{name}:memory"] = self.percentage(
                node.get("memory_used"),
                node.get("memory_total")
            )

            rootfs = node.get("rootfs") or {}

            metrics[f"node:{name}:disk"] = self.percentage(
                rootfs.get("used"),
                rootfs.get("total")
            )

        for vm in inventory.get("vms", []):

            if vm.get("status") != "running":
                continue

            vm_id = vm.get("vmid")
            name = vm.get("name", str(vm_id))

            metrics[f"vm:{vm_id}:{name}:cpu"] = (
                vm.get("cpu_usage") * 100
                if vm.get("cpu_usage") is not None else None
            )

            metrics[f"vm:{vm_id}:{name}:memory"] = self.percentage(
                vm.get("memory_used"),
                vm.get("memory_total")
            )

        return {
            key: value
            for key, value in metrics.items()
            if value is not None
        }

    def analyse(self, snapshots):

        print("\n" + "=" * 65)
        print("              AGENTICOPS ANOMALY DETECTION")
        print("=" * 65)

        if len(snapshots) < self.baseline + 1:
            print(
                f"\nInsufficient data. Need at least "
                f"{self.baseline + 1} snapshots."
            )
            return

        history = [
            self.extract_metrics(snapshot)
            for snapshot in snapshots
        ]

        current = history[-1]
        anomalies = []

        for key, current_value in current.items():

            previous_values = [
                snapshot[key]
                for snapshot in history[:-1]
                if key in snapshot
            ]

            if len(previous_values) < self.baseline:
                continue

            baseline_values = previous_values[-self.baseline:]

            average = mean(baseline_values)
            deviation = pstdev(baseline_values)

            threshold = max(3 * deviation, 5.0)
            difference = current_value - average

            if abs(difference) > threshold:

                anomalies.append({
                    "metric": key,
                    "current": current_value,
                    "baseline": average,
                    "difference": difference,
                    "threshold": threshold
                })

        print(f"\nSnapshots analysed: {len(snapshots)}")
        print(f"Baseline readings: {self.baseline}")
        print(f"Metrics evaluated: {len(current)}")

        print("\nDETECTION RESULTS")
        print("-" * 65)

        if not anomalies:
            print("No anomalies detected.")
        else:
            for anomaly in anomalies:

                direction = (
                    "INCREASE" if anomaly["difference"] > 0
                    else "DECREASE"
                )

                print(f"\n[ANOMALY] {anomaly['metric']}")
                print(f"  Direction: {direction}")
                print(f"  Baseline:  {anomaly['baseline']:.2f}%")
                print(f"  Current:   {anomaly['current']:.2f}%")
                print(
                    f"  Deviation: "
                    f"{anomaly['difference']:+.2f} percentage points"
                )

        print("\n" + "=" * 65)


def main():

    parser = argparse.ArgumentParser(
        description="AgenticOps anomaly detection"
    )

    parser.add_argument(
        "--baseline",
        type=int,
        default=5,
        help="Number of previous readings used for baseline"
    )

    args = parser.parse_args()

    if args.baseline < 2:
        parser.error("--baseline must be at least 2")

    detector = AnomalyDetector(baseline=args.baseline)
    snapshots = detector.load_snapshots()
    detector.analyse(snapshots)


if __name__ == "__main__":
    main()
