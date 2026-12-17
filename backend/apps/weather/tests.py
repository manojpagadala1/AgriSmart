from unittest.mock import patch

from django.test import SimpleTestCase, override_settings

from .services import FORECAST_DAYS, fetch_weather


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


def open_meteo_payload():
    return {
        "current": {
            "temperature_2m": 22.0,
            "relative_humidity_2m": 70,
            "precipitation": 0.0,
            "wind_speed_10m": 5.0,
            "weather_code": 1,
        },
        "daily": {
            "time": [f"2026-12-{day:02d}" for day in range(1, FORECAST_DAYS + 1)],
            "weather_code": [1] * FORECAST_DAYS,
            "temperature_2m_max": [30.0] * FORECAST_DAYS,
            "temperature_2m_min": [20.0] * FORECAST_DAYS,
            "precipitation_sum": [0.0] * FORECAST_DAYS,
            "precipitation_probability_max": [0] * FORECAST_DAYS,
            "wind_speed_10m_max": [10.0] * FORECAST_DAYS,
        },
        "timezone": "Asia/Kolkata",
    }


class WeatherForecastTests(SimpleTestCase):
    @override_settings(AI_CONFIG={"WEATHER_PROVIDER": "open_meteo"})
    @patch("apps.weather.services.requests.get")
    def test_open_meteo_requests_and_returns_seven_forecast_days(self, get):
        get.return_value = FakeResponse(open_meteo_payload())

        result = fetch_weather(lat=16.3, lon=80.4)

        self.assertEqual(len(result["forecast"]), FORECAST_DAYS)
        self.assertEqual(get.call_args.kwargs["params"]["forecast_days"], FORECAST_DAYS)

    @override_settings(
        AI_CONFIG={
            "WEATHER_PROVIDER": "openweathermap",
            "OPENWEATHER_API_KEY": "test-key",
        }
    )
    @patch("apps.weather.services.requests.get")
    def test_openweathermap_current_conditions_include_seven_day_forecast(self, get):
        get.side_effect = [
            FakeResponse(
                {
                    "coord": {"lat": 16.3, "lon": 80.4},
                    "name": "Guntur",
                    "sys": {"country": "IN"},
                    "main": {"temp": 22.0, "humidity": 70},
                    "wind": {"speed": 1.4},
                    "weather": [{"description": "clear sky"}],
                }
            ),
            FakeResponse(open_meteo_payload()),
        ]

        result = fetch_weather(location="Guntur")

        self.assertEqual(len(result["forecast"]), FORECAST_DAYS)
        self.assertIn("Open-Meteo 7-day forecast", result["source"])
