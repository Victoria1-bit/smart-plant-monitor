def test_empty_database_gets_a_week_of_simulated_readings(signed_in):
    readings = signed_in.get("/api/readings?hours=200").json()
    assert len(readings) == 7 * 24
    assert all(r["simulated"] for r in readings)


def test_reading_has_every_sensor(signed_in):
    reading = signed_in.get("/api/reading").json()
    assert reading["soil"] in ("Dry", "Wet")
    assert reading["light"] in ("Light", "Dark")
    assert isinstance(reading["temperature"], float)
    assert isinstance(reading["humidity"], float)
    # The LED follows the soil
    assert reading["led"] == ("On" if reading["soil"] == "Dry" else "Off")


def test_readings_are_newest_first(signed_in):
    times = [r["timestamp"] for r in signed_in.get("/api/readings?limit=10").json()]
    assert len(times) == 10
    assert times == sorted(times, reverse=True)


def test_settings_start_at_15_and_28(signed_in):
    assert signed_in.get("/api/settings").json() == {"min_temperature": 15, "max_temperature": 28}


def test_settings_are_saved(signed_in):
    response = signed_in.put("/api/settings", json={"min_temperature": 12, "max_temperature": 25})
    assert response.status_code == 200
    assert signed_in.get("/api/settings").json() == {"min_temperature": 12, "max_temperature": 25}


def test_lowest_temperature_must_be_below_highest(signed_in):
    response = signed_in.put("/api/settings", json={"min_temperature": 25, "max_temperature": 20})
    assert response.status_code == 400


def test_out_of_range_settings_are_refused(signed_in):
    response = signed_in.put("/api/settings", json={"min_temperature": -50, "max_temperature": 200})
    assert response.status_code == 422


def test_temperature_status_follows_the_saved_range(signed_in):
    temperature = signed_in.get("/api/status").json()["reading"]["temperature"]
    # Put the range above the reading: it must now count as too cold
    signed_in.put("/api/settings", json={"min_temperature": 30, "max_temperature": 45})
    if temperature < 30:
        assert signed_in.get("/api/status").json()["reading"]["temperature_status"] == "Too cold"


def test_sensor_shows_offline_with_only_simulated_readings(signed_in):
    assert signed_in.get("/api/status").json()["sensor_connected"] is False
