// Fills in the dashboard from the API.

let chartReadings = [];
let chartLevels = null;

function drawCharts() {
    if (!chartLevels) {
        return;
    }
    drawLineChart(document.getElementById("temperature-chart"), chartReadings, {
        key: "temperature", unit: "°C", label: "Temperature", min: 0, max: 40,
        bandLow: chartLevels.min_temperature, bandHigh: chartLevels.max_temperature,
    });
    drawLineChart(document.getElementById("humidity-chart"), chartReadings, {
        key: "humidity", unit: "%", label: "Humidity", min: 0, max: 100,
    });
}

function showCurrent(data) {
    const reading = data.reading;
    const sensorState = document.getElementById("sensor-state");
    sensorState.textContent = data.sensor_connected ? "Sensor online." : "Sensor offline: no reading from the Pi in the last 3 minutes.";
    sensorState.className = data.sensor_connected ? "ok" : "offline";

    if (!reading) {
        return;
    }
    document.getElementById("last-reading").textContent =
        formatDateTime(reading.timestamp) + (reading.simulated ? " (simulated)" : "");

    const soil = document.getElementById("soil");
    soil.textContent = reading.soil;
    soil.className = "value " + reading.soil.toLowerCase();
    document.getElementById("soil-note").textContent = reading.soil === "Dry" ? "Time to water the plant." : "The soil has enough water.";
    showPlantPicture(reading);

    document.getElementById("temperature").textContent = valueOrDash(reading.temperature);
    const tempStatus = document.getElementById("temperature-status");
    tempStatus.textContent = reading.temperature_status;
    tempStatus.className = "status " + temperatureClass(reading.temperature_status);

    document.getElementById("humidity").textContent = valueOrDash(reading.humidity);
    document.getElementById("light").textContent = reading.light || "--";

    const ledOn = reading.led === "On";
    document.getElementById("led-text").textContent = ledOn ? "On: the soil is dry" : "Off: the soil has enough water";
    document.getElementById("light-dot").classList.toggle("on", ledOn);

    document.getElementById("levels-note").textContent =
        `Comfortable range: ${data.settings.min_temperature} to ${data.settings.max_temperature} °C (change it in Settings).`;
}

// Happy plant when the soil is wet, drooping plant when it needs water
function showPlantPicture(reading) {
    const dry = reading.soil === "Dry";
    const picture = document.getElementById("plant-picture");
    picture.src = dry ? "/static/images/plant-thirsty.svg" : "/static/images/plant-happy.svg";
    picture.alt = dry ? "A thirsty, drooping plant" : "A happy, healthy plant";
    document.getElementById("plant-headline").textContent = dry ? "Your plant is thirsty" : "Your plant is happy";
    let advice = dry ? "The soil is dry. Give it some water and the red light will go off." : "The soil has enough water.";
    if (reading.temperature_status === "Too cold" || reading.temperature_status === "Too hot") {
        advice += ` It is ${reading.temperature_status.toLowerCase()} (${reading.temperature} °C).`;
    }
    document.getElementById("plant-advice").textContent = advice;
}

function showRecent(readings) {
    const body = document.getElementById("recent-readings");
    body.innerHTML = "";
    for (const reading of readings) {
        addReadingRow(body, reading);
    }
}

async function loadDashboard() {
    const message = document.getElementById("page-message");
    try {
        const data = await callApi("/api/status");
        const readings = await callApi("/api/readings?limit=10");
        const newChartData = await callApi("/api/readings?hours=24");
        const changed = JSON.stringify([newChartData, data.settings]) !== JSON.stringify([chartReadings, chartLevels]);
        chartReadings = newChartData;
        chartLevels = data.settings;
        showCurrent(data);
        showRecent(readings);
        if (changed) {
            drawCharts();
        }
        showMessage(message, data.reading ? "" : "No readings yet. Start the publisher on the Pi.");
    } catch (error) {
        showMessage(message, error.message, true);
    }
}

loadDashboard();

// Keep the page up to date without reloading it
setInterval(loadDashboard, 10000);
redrawOnResize(drawCharts);
