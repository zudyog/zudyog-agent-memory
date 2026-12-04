import httpx

import tools
from tools import c_to_f, get_weather


def fake_fetch(results):
    def fetch(url, params):
        return {"results": results} if url == tools.GEOCODE_URL else {"current": {"temperature_2m": 25.3}}
    return fetch


PUNE = {"name": "Pune", "admin1": "Maharashtra", "country": "India", "latitude": 18.5, "longitude": 73.9}


def test_c_to_f():
    assert c_to_f(31) == 87.8
    assert c_to_f(0) == 32.0


def test_get_weather_known_city(monkeypatch):
    monkeypatch.setattr(tools, "fetch_json", fake_fetch([PUNE]))
    assert get_weather("pune") == "Pune, Maharashtra, India: 25.3 C"


def test_get_weather_rejects_a_near_match(monkeypatch):
    monkeypatch.setattr(tools, "fetch_json", fake_fetch([{**PUNE, "name": "Genoa"}]))
    assert get_weather("Goa") == "No city found with the name Goa."


def test_get_weather_without_network_does_not_crash(monkeypatch):
    def offline(url, params):
        raise httpx.ConnectError("network is unreachable")
    monkeypatch.setattr(tools, "fetch_json", offline)
    assert get_weather("Pune") == "Could not get the weather: network is unreachable"
