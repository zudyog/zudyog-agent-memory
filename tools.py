"""Tools the agent can call. Plain Python functions: the docstring tells the model when to use each one."""
import httpx

# Open-Meteo (https://open-meteo.com): free for non-commercial use, no API key. Weather data under CC BY 4.0.
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_json(url, params):
    response = httpx.get(url, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def get_weather(city: str) -> str:
    """Get the current temperature in Celsius for a city."""
    try:
        found = fetch_json(GEOCODE_URL, {"name": city, "count": 10, "language": "en", "format": "json"})
        # the search also returns near matches ("Goa" finds Genoa), so only accept the exact name
        places = [p for p in found.get("results", []) if p["name"].casefold() == city.strip().casefold()]
        if not places:
            return f"No city found with the name {city}."
        place = places[0]
        data = fetch_json(FORECAST_URL, {"latitude": place["latitude"], "longitude": place["longitude"], "current": "temperature_2m"})
        temp = data["current"]["temperature_2m"]
    except (httpx.HTTPError, ValueError, KeyError) as error:
        return f"Could not get the weather: {error}"
    where = ", ".join(p for p in (place["name"], place.get("admin1"), place.get("country")) if p)
    return f"{where}: {temp} C"


def c_to_f(celsius: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit."""
    return round(celsius * 9 / 5 + 32, 1)


TOOLS = [get_weather, c_to_f]
AVAILABLE = {t.__name__: t for t in TOOLS}
