# Example mapping based on weather_conditions.json from WeatherAPI.com
# Download full JSON list from https://www.weatherapi.com/docs/weather_conditions.json

CODE_TO_EMOJI = {
    1000: "☀️",  # Sunny / Clear
    1003: "🌤️",  # Partly cloudy
    1006: "☁️",  # Cloudy
    1009: "🌥️",  # Overcast
    1030: "🌫️",  # Mist
    1063: "🌦️",  # Patchy rain possible
    # ... include all codes you need ...
    1183: "🌧️",  # Light rain
    1186: "🌧️",  # Moderate rain
    1210: "🌨️",  # Light snow
    1225: "❄️",  # Heavy snow
    1273: "⛈️",  # Thundery outbreaks possible
    1276: "🌩️",  # Moderate or heavy thunderstorms
    1279: "🌩️",  # Thunder with hail
    1282: "⛈️",  # Severe thunderstorms
    # Add atmospheric conditions
    1069: "🌧️",  # Patchy snow possible
    1117: "❄️",  # Blizzard
}

def condition_code_to_emoji(code: int) -> str:
    """
    Convert a WeatherAPI condition code into an emoji.
    Falls back to an umbrella if unknown.
    """
    return CODE_TO_EMOJI.get(code, "🌂")
