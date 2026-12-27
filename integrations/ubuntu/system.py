import platform
import psutil
from datetime import datetime


def get_system_info():
    return {
        "hostname": platform.node(),
        "operating_system": platform.system(),
        "distribution": platform.freedesktop_os_release().get("PRETTY_NAME", "Unknown"),
        "kernel": platform.release(),
        "architecture": platform.machine(),
        "cpu_cores_physical": psutil.cpu_count(logical=False),
        "cpu_cores_logical": psutil.cpu_count(logical=True),
        "boot_time": datetime.fromtimestamp(
            psutil.boot_time()
        ).isoformat()
    }


def get_cpu_usage():
    return {
        "usage_percent": psutil.cpu_percent(interval=1),
        "cores_logical": psutil.cpu_count(logical=True),
        "load_average": (
            psutil.getloadavg()
            if hasattr(psutil, "getloadavg")
            else None
        )
    }


def get_memory_usage():
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()

    return {
        "ram_total_gb": round(memory.total / (1024 ** 3), 2),
        "ram_used_gb": round(memory.used / (1024 ** 3), 2),
        "ram_available_gb": round(memory.available / (1024 ** 3), 2),
        "ram_usage_percent": memory.percent,
        "swap_total_gb": round(swap.total / (1024 ** 3), 2),
        "swap_used_gb": round(swap.used / (1024 ** 3), 2),
        "swap_usage_percent": swap.percent
    }


def get_disk_usage():
    disk = psutil.disk_usage("/")

    return {
        "mount_point": "/",
        "total_gb": round(disk.total / (1024 ** 3), 2),
        "used_gb": round(disk.used / (1024 ** 3), 2),
        "free_gb": round(disk.free / (1024 ** 3), 2),
        "usage_percent": disk.percent
    }


def get_processes(limit=10):
    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "status", "memory_percent"]
    ):
        try:
            processes.append(process.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    processes.sort(
        key=lambda process: process.get("memory_percent") or 0,
        reverse=True
    )

    return processes[:limit]
