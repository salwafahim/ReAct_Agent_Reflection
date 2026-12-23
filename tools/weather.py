import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = 10  # seconds

# Open-Meteo weather codes -> readable text
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail",
}


def _get_json(url, params):
    """Send a GET request and return the JSON response."""
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()  # raises HTTPError for 4xx/5xx
    return response.json()


def _get_coordinates(city):
    """Convert a city name to latitude/longitude. Returns None if not found."""
    params = {"name": city, "count": 1, "language": "en", "format": "json"}
    data = _get_json(GEOCODING_URL, params)
    results = data.get("results")
    if not results:
        return None
    place = results[0]
    return {
        "name": place["name"],
        "country": place.get("country", ""),
        "latitude": place["latitude"],
        "longitude": place["longitude"],
    }


def get_weather(city):
    """Get current weather for a city. Returns a summary or an ERROR message."""
    if not isinstance(city, str) or not city.strip():
        return "ERROR: City name is empty"

    city = city.strip()
    if len(city) > 100:
        return "ERROR: City name is too long"

    try:
        location = _get_coordinates(city)
        if location is None:
            return f"ERROR: City '{city}' not found"

        params = {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min",
            "forecast_days": 1,
            "timezone": "auto",
        }
        data = _get_json(FORECAST_URL, params)

        current = data["current"]
        daily = data["daily"]
        condition = WEATHER_CODES.get(current["weather_code"], "Unknown")

        return (
            f"{location['name']}, {location['country']}: "
            f"{current['temperature_2m']}°C, {condition}, "
            f"humidity {current['relative_humidity_2m']}%, "
            f"wind {current['wind_speed_10m']} km/h. "
            f"Today's high {daily['temperature_2m_max'][0]}°C, "
            f"low {daily['temperature_2m_min'][0]}°C."
        )

    except requests.exceptions.Timeout:
        return "ERROR: Weather API request timed out"
    except requests.exceptions.ConnectionError:
        return "ERROR: Could not connect to weather API (check internet)"
    except requests.exceptions.HTTPError as e:
        return f"ERROR: Weather API returned status {e.response.status_code}"
    except (KeyError, IndexError, ValueError):
        return "ERROR: Unexpected response from weather API"


# For testing only
if __name__ == "__main__":
    tests = ["Lahore", "London", "xyzabc123", ""]
    for test in tests:
        print(f"{test!r:14} -> {get_weather(test)}")