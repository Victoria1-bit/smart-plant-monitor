// Loads and saves the comfortable temperature range.

const NUMBER_FIELDS = ["min_temperature", "max_temperature"];
const form = document.getElementById("settings-form");
const message = document.getElementById("settings-message");

async function loadSettings() {
    try {
        const settings = await callApi("/api/settings");
        for (const field of NUMBER_FIELDS) {
            document.getElementById(field).value = settings[field];
        }
    } catch (error) {
        showMessage(message, error.message, true);
    }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const values = {};
    for (const field of NUMBER_FIELDS) {
        values[field] = Number(document.getElementById(field).value);
    }

    if (values.min_temperature >= values.max_temperature) {
        showMessage(message, "The lowest temperature must be below the highest.", true);
        return;
    }

    try {
        await sendJson("/api/settings", "PUT", values);
        showMessage(message, "Settings saved.");
    } catch (error) {
        showMessage(message, error.message, true);
    }
});

loadSettings();
