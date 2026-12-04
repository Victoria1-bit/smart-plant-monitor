// Shows past readings as charts and a table.

let readings = [];
let levels = null;

function drawCharts() {
    if (!levels) {
        return;
    }
    drawLineChart(document.getElementById("temperature-chart"), readings, {
        key: "temperature", unit: "°C", label: "Temperature", min: 0, max: 40,
        bandLow: levels.min_temperature, bandHigh: levels.max_temperature,
    });
    drawLineChart(document.getElementById("humidity-chart"), readings, {
        key: "humidity", unit: "%", label: "Humidity", min: 0, max: 100,
    });
}

function showTable(rows) {
    const body = document.getElementById("history-table");
    body.innerHTML = "";
    for (const reading of rows) {
        addReadingRow(body, reading);
    }
}

function showSummary() {
    const summary = document.getElementById("summary");
    if (readings.length === 0) {
        summary.textContent = "No readings in this time range.";
        return;
    }
    const temps = readings.map((r) => r.temperature).filter((t) => t !== null);
    const dryShare = Math.round((100 * readings.filter((r) => r.soil === "Dry").length) / readings.length);
    const tempText = temps.length
        ? `Temperature ${Math.min(...temps)} to ${Math.max(...temps)} °C. `
        : "";
    summary.textContent = `${readings.length} readings. ${tempText}Soil was dry in ${dryShare}% of them.`;
}

function filteredReadings() {
    const soil = document.getElementById("soil-filter").value;
    return soil ? readings.filter((r) => r.soil === soil) : readings;
}

async function loadHistory() {
    const message = document.getElementById("page-message");
    try {
        levels = await callApi("/api/settings");
        const hours = document.getElementById("range").value;
        readings = await callApi(`/api/readings?hours=${hours}`);
        drawCharts();
        showSummary();
        showTable(filteredReadings());
        showMessage(message, "");
    } catch (error) {
        showMessage(message, error.message, true);
    }
}

function downloadCsv() {
    const lines = ["timestamp,soil,temperature,humidity,light,led,simulated"];
    for (const r of filteredReadings()) {
        lines.push([r.timestamp, r.soil, r.temperature ?? "", r.humidity ?? "", r.light ?? "", r.led, r.simulated].join(","));
    }

    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([lines.join("\n")], { type: "text/csv" }));
    link.download = "plant-readings.csv";
    link.click();
    URL.revokeObjectURL(link.href);
}

document.getElementById("download").addEventListener("click", downloadCsv);
document.getElementById("range").addEventListener("change", loadHistory);
document.getElementById("soil-filter").addEventListener("change", () => showTable(filteredReadings()));

loadHistory();
redrawOnResize(drawCharts);
