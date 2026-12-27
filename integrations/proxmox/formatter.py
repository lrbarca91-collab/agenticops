def format_bytes(value):
    if value is None:
        return "N/A"
    return f"{value / (1024 ** 3):.2f} GiB"


def format_cpu(value):
    if value is None:
        return "N/A"
    return f"{value * 100:.2f}%"


def format_uptime(seconds):
    if seconds is None:
        return "N/A"

    days, remainder = divmod(int(seconds), 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)

    return f"{days}d {hours}h {minutes}m"


def print_inventory(inventory):
    print("\n" + "=" * 65)
    print("          AGENTICOPS INFRASTRUCTURE REPORT")
    print("=" * 65)

    for node in inventory["nodes"]:
        print("\nNODE")
        print("-" * 65)
        print(f"Name:          {node['name']}")
        print(f"Status:        {node['status']}")
        print(f"CPU:           {format_cpu(node['cpu_usage'])}")
        print(f"CPU cores:     {node['cpu_cores']}")
        print(
            f"Memory:        {format_bytes(node['memory_used'])}"
            f" / {format_bytes(node['memory_total'])}"
        )
        print(f"Uptime:        {format_uptime(node['uptime'])}")

        rootfs = node.get("rootfs") or {}
        print(
            f"Root filesystem: {format_bytes(rootfs.get('used'))}"
            f" / {format_bytes(rootfs.get('total'))}"
        )

    vms = inventory["vms"]
    running = sum(vm["status"] == "running" for vm in vms)
    stopped = sum(vm["status"] == "stopped" for vm in vms)

    print("\nVIRTUAL MACHINES")
    print("-" * 65)
    print(f"Total: {len(vms)} | Running: {running} | Stopped: {stopped}")

    print(
        f"\n{'VMID':<7}{'NAME':<23}{'STATUS':<12}"
        f"{'CPU':<10}{'MEMORY':<15}"
    )
    print("-" * 65)

    for vm in vms:
        print(
            f"{vm['vmid']:<7}"
            f"{vm['name']:<23}"
            f"{vm['status']:<12}"
            f"{format_cpu(vm['cpu_usage']):<10}"
            f"{format_bytes(vm['memory_used']):<15}"
        )

    print("\n" + "=" * 65)
