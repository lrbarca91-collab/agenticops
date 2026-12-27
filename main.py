import argparse

from integrations.proxmox.client import ProxmoxClient
from integrations.proxmox.inventory import ProxmoxInventory
from integrations.proxmox.formatter import print_inventory
from monitoring.collector import MetricsCollector


def main():

    parser = argparse.ArgumentParser(
        description="AgenticOps infrastructure monitoring"
    )

    parser.add_argument(
        "--monitor",
        action="store_true",
        help="Start continuous metrics collection"
    )

    parser.add_argument(
        "--interval",
        type=int,
        default=30,
        help="Collection interval in seconds"
    )

    args = parser.parse_args()

    if args.interval < 1:
        parser.error("--interval must be at least 1 second")

    client = ProxmoxClient()

    try:
        print("\nConnecting to Proxmox...")

        version = client.test_connection()
        print(f"Connected: Proxmox {version['version']}")

        inventory = ProxmoxInventory(client)

        if args.monitor:
            collector = MetricsCollector(
                inventory,
                interval=args.interval
            )
            collector.run()

        else:
            result = inventory.get_inventory()
            print_inventory(result)

    finally:
        client.close()


if __name__ == "__main__":
    main()
