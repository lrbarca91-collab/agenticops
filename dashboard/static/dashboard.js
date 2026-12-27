let performanceChart = null;

function formatBytes(bytes) {
    if (bytes === null || bytes === undefined) return "N/A";
    return (bytes / (1024 ** 3)).toFixed(2) + " GiB";
}

function setProgress(id, value) {
    const element = document.getElementById(id);
    element.style.width = Math.max(0, Math.min(100, value)) + "%";
}

async function fetchJSON(endpoint) {
    const response = await fetch(endpoint);

    if (!response.ok) {
        throw new Error(`Request failed: ${endpoint}`);
    }

    return response.json();
}

function renderHost(node) {
    const cpu = (node.cpu_usage ?? 0) * 100;
    const memory = node.memory_total
        ? node.memory_used / node.memory_total * 100
        : 0;

    const disk = node.rootfs?.total
        ? node.rootfs.used / node.rootfs.total * 100
        : 0;

    document.getElementById("host-cpu").textContent =
        cpu.toFixed(2) + "%";

    document.getElementById("cpu-cores").textContent =
        `${node.cpu_cores ?? "N/A"} CPU cores`;

    document.getElementById("host-memory").textContent =
        memory.toFixed(2) + "%";

    document.getElementById("memory-detail").textContent =
        `${formatBytes(node.memory_used)} / ${formatBytes(node.memory_total)}`;

    document.getElementById("host-disk").textContent =
        disk.toFixed(2) + "%";

    document.getElementById("disk-detail").textContent =
        `${formatBytes(node.rootfs?.used)} / ${formatBytes(node.rootfs?.total)}`;

    setProgress("cpu-bar", cpu);
    setProgress("memory-bar", memory);
    setProgress("disk-bar", disk);

    document.getElementById("health-status").textContent =
        node.status === "online" ? "HOST ONLINE" : "HOST OFFLINE";
}

function renderVMs(data) {
    const vms = data.vms;
    const running = vms.filter(vm => vm.status === "running").length;
    const stopped = vms.filter(vm => vm.status === "stopped").length;

    document.getElementById("vm-total").textContent = vms.length;
    document.getElementById("vm-detail").textContent =
        `${running} running · ${stopped} stopped`;

    document.getElementById("vm-count-label").textContent =
        `${vms.length} MACHINES`;

    setProgress("running-bar", vms.length ? running / vms.length * 100 : 0);

    const tbody = document.getElementById("vm-table");

    tbody.innerHTML = vms.map(vm => {
        const memory = vm.memory_total
            ? (vm.memory_used / vm.memory_total * 100).toFixed(1) + "%"
            : "N/A";

        const cpu = vm.cpu_usage !== null && vm.cpu_usage !== undefined
            ? (vm.cpu_usage * 100).toFixed(2) + "%"
            : "N/A";

        const safeName = String(vm.name ?? "")
            .replace(/[&<>"']/g, char => ({
                "&": "&amp;",
                "<": "&lt;",
                ">": "&gt;",
                '"': "&quot;",
                "'": "&#39;"
            })[char]);

        return `
            <tr>
                <td>${vm.vmid}</td>
                <td>${safeName}</td>
                <td>${vm.type ?? "N/A"}</td>
                <td><span class="status ${vm.status}">${vm.status}</span></td>
                <td>${cpu}</td>
                <td>${memory}</td>
            </tr>
        `;
    }).join("");
}

function renderAlerts(data) {
    const container = document.getElementById("alert-list");

    if (!data.alerts.length) {
        container.innerHTML =
            '<div class="no-alerts">✓ No active alerts in latest snapshot.</div>';
        return;
    }

    container.innerHTML = data.alerts.map(alert => `
        <div class="alert-item">
            <strong>${alert.severity} — ${alert.resource}</strong>
            <span>${alert.message}</span>
        </div>
    `).join("");
}

function renderChart(snapshots) {
    const labels = [];
    const cpu = [];
    const memory = [];
    const disk = [];

    snapshots.forEach(snapshot => {
        const node = snapshot.inventory.nodes[0];
        if (!node) return;

        labels.push(new Date(snapshot.timestamp).toLocaleTimeString());

        cpu.push((node.cpu_usage ?? 0) * 100);

        memory.push(
            node.memory_total
                ? node.memory_used / node.memory_total * 100
                : 0
        );

        disk.push(
            node.rootfs?.total
                ? node.rootfs.used / node.rootfs.total * 100
                : 0
        );
    });

    const context = document.getElementById("performance-chart");

    if (performanceChart) {
        performanceChart.destroy();
    }

    performanceChart = new Chart(context, {
        type: "line",
        data: {
            labels,
            datasets: [
                {
                    label: "CPU",
                    data: cpu,
                    borderColor: "#61d6ae",
                    tension: 0.3
                },
                {
                    label: "Memory",
                    data: memory,
                    borderColor: "#70a9ff",
                    tension: 0.3
                },
                {
                    label: "Disk",
                    data: disk,
                    borderColor: "#e5b96c",
                    tension: 0.3
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: "#aab7c8" }
                }
            },
            scales: {
                x: {
                    ticks: { color: "#8d9bb0" },
                    grid: { color: "#263448" }
                },
                y: {
                    min: 0,
                    max: 100,
                    ticks: {
                        color: "#8d9bb0",
                        callback: value => value + "%"
                    },
                    grid: { color: "#263448" }
                }
            }
        }
    });
}

async function refreshDashboard() {
    try {
        const [health, vms, alerts, history] = await Promise.all([
            fetchJSON("/api/health"),
            fetchJSON("/api/vms"),
            fetchJSON("/api/alerts"),
            fetchJSON("/api/history?limit=50")
        ]);

        if (!health.nodes.length) {
            throw new Error("No Proxmox host data available");
        }

        renderHost(health.nodes[0]);
        renderVMs(vms);
        renderAlerts(alerts);
        renderChart(history.snapshots);

        document.getElementById("last-updated").textContent =
            "Updated " + new Date(health.timestamp).toLocaleTimeString("de-DE", {
                timeZone: "Europe/Berlin",
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit"
            });

    } catch (error) {
        console.error("Dashboard refresh failed:", error);

        document.getElementById("health-status").textContent =
            "DATA UNAVAILABLE";

        document.getElementById("last-updated").textContent =
            "API connection failed";
    }
}

document.getElementById("refresh-button")
    .addEventListener("click", refreshDashboard);

refreshDashboard();
setInterval(refreshDashboard, 10000);
