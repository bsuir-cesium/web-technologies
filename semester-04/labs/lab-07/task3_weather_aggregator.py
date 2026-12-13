import argparse
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from statistics import mean

import requests


@dataclass
class CityCoords:
    lat: float
    lon: float
    name: str


def geocode_city(city: str) -> CityCoords:
    url = "https://geocoding-api.open-meteo.com/v1/search"
    response = requests.get(url, params={"name": city, "count": 1, "language": "en"}, timeout=20)
    response.raise_for_status()
    payload = response.json()
    results = payload.get("results") or []
    if not results:
        raise ValueError(f"City '{city}' not found")
    first = results[0]
    return CityCoords(lat=first["latitude"], lon=first["longitude"], name=first["name"])


def tomorrow_date_iso() -> str:
    return (datetime.now(UTC) + timedelta(days=1)).date().isoformat()


def source_open_meteo(coords: CityCoords) -> float:
    day = tomorrow_date_iso()
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": coords.lat,
            "longitude": coords.lon,
            "daily": "temperature_2m_max,temperature_2m_min",
            "timezone": "UTC",
            "start_date": day,
            "end_date": day,
        },
        timeout=20,
    )
    response.raise_for_status()
    daily = response.json()["daily"]
    return float((daily["temperature_2m_max"][0] + daily["temperature_2m_min"][0]) / 2)


def source_met_no(coords: CityCoords) -> float:
    response = requests.get(
        "https://api.met.no/weatherapi/locationforecast/2.0/compact",
        params={"lat": coords.lat, "lon": coords.lon},
        headers={"User-Agent": "VT-lab7-weather-aggregator/1.0"},
        timeout=20,
    )
    response.raise_for_status()
    data = response.json()["properties"]["timeseries"]
    target_day = tomorrow_date_iso()
    temps = []
    for item in data:
        timestamp = item["time"]
        if timestamp.startswith(target_day):
            details = item["data"].get("instant", {}).get("details", {})
            temp = details.get("air_temperature")
            if temp is not None:
                temps.append(temp)
    if not temps:
        raise ValueError("No met.no forecast for tomorrow")
    return float(mean(temps))


def source_wttr(city: str) -> float:
    response = requests.get(f"https://wttr.in/{city}", params={"format": "j1"}, timeout=20)
    response.raise_for_status()
    weather = response.json()["weather"]
    if len(weather) < 2:
        raise ValueError("No wttr.in forecast for tomorrow")
    tomorrow = weather[1]
    return (float(tomorrow["maxtempC"]) + float(tomorrow["mintempC"])) / 2


def source_7timer(coords: CityCoords) -> float:
    response = requests.get(
        "https://www.7timer.info/bin/civillight.php",
        params={"lat": coords.lat, "lon": coords.lon, "ac": 0, "unit": "metric", "output": "json"},
        timeout=20,
    )
    response.raise_for_status()
    series = response.json().get("dataseries", [])
    if len(series) < 2:
        raise ValueError("No 7timer forecast for tomorrow")
    tomorrow = series[1]
    return (float(tomorrow["temp2m"]["max"]) + float(tomorrow["temp2m"]["min"])) / 2


def source_open_meteo_alt(coords: CityCoords) -> float:
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": coords.lat,
            "longitude": coords.lon,
            "hourly": "temperature_2m",
            "forecast_days": 2,
            "timezone": "UTC",
        },
        timeout=20,
    )
    response.raise_for_status()
    payload = response.json()
    times = payload["hourly"]["time"]
    temps = payload["hourly"]["temperature_2m"]
    target_day = tomorrow_date_iso()
    selected = [t for time, t in zip(times, temps, strict=False) if time.startswith(target_day)]
    if not selected:
        raise ValueError("No alternate open-meteo hourly forecast for tomorrow")
    return float(mean(selected))


def aggregate_weather(city: str) -> None:
    from collections.abc import Callable

    coords = geocode_city(city)
    sources: dict[str, Callable[[], float]] = {
        "open-meteo daily": lambda: source_open_meteo(coords),
        "met.no": lambda: source_met_no(coords),
        "wttr.in": lambda: source_wttr(coords.name),
        "7timer": lambda: source_7timer(coords),
        "open-meteo hourly": lambda: source_open_meteo_alt(coords),
    }

    results: dict[str, float] = {}
    for name, fn in sources.items():
        try:
            value = fn()
            results[name] = value
            print(f"{name:20} -> {value:.2f} °C")
        except Exception as exc:
            print(f"{name:20} -> failed ({exc})")

    if not results:
        raise RuntimeError("No weather source returned data")

    avg = float(mean(results.values()))
    print("-" * 40)
    print(f"City: {coords.name} ({coords.lat:.4f}, {coords.lon:.4f})")
    print(f"Tomorrow average forecast temperature: {avg:.2f} °C")
    print(f"Successful sources: {len(results)}/{len(sources)}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Aggregate tomorrow temperature forecast from at least 5 weather sources."
    )
    parser.add_argument("city", help="City name, e.g. Minsk")
    args = parser.parse_args()
    aggregate_weather(args.city)


if __name__ == "__main__":
    main()
