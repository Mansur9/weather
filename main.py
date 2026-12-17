from collections.abc import AsyncIterator

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel

from settings import settings


class WeatherData(BaseModel):
    """Normalized weather data for current conditions."""

    temperature: float
    wind_speed: float
    source: str


class ForecastDay(BaseModel):
    """Normalized weather data for a single day forecast."""

    date: str
    temperature: float
    wind_speed: float
    source: str


class ForecastData(BaseModel):
    """Normalized multi-day forecast."""

    days: list[ForecastDay]
    source: str


app = FastAPI(
    title="Weather Proxy Service",
    description="Proxies requests to Open-Meteo, normalizing the response.",
    version="1.0.0",
)


async def get_http_client() -> AsyncIterator[httpx.AsyncClient]:
    """Provides an async HTTP client with configured timeout."""
    async with httpx.AsyncClient(timeout=settings.request_timeout) as client:
        yield client


@app.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "ok"}


@app.get("/weather", response_model=WeatherData)
async def get_current_weather(
    latitude: float = Query(..., ge=-90, le=90, description="Latitude must be between -90 and 90."),
    longitude: float = Query(
        ..., ge=-180, le=180, description="Longitude must be between -180 and 180."
    ),
    client: httpx.AsyncClient = Depends(get_http_client),
) -> WeatherData:
    """Retrieves and normalizes the current weather conditions."""
    try:
        response = await client.get(
            settings.open_meteo_base_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,wind_speed_10m",
            },
        )
        response.raise_for_status()
        data = response.json()

        current = data.get("current")
        if not current:
            raise ValueError("Current weather data not found in response.")

        temperature = current.get("temperature_2m")
        wind_speed = current.get("wind_speed_10m")
        if temperature is None or wind_speed is None:
            raise ValueError("Missing required weather measurements in response.")

        return WeatherData(
            temperature=temperature,
            wind_speed=wind_speed,
            source="open-meteo",
        )
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=f"External API error: {e.response.status_code}",
        ) from e
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=503,
            detail="External API connection failed or timed out.",
        ) from e
    except ValueError as e:
        raise HTTPException(status_code=500, detail=f"Data normalization error: {e}") from e


@app.get("/forecast", response_model=ForecastData)
async def get_multi_day_forecast(
    latitude: float = Query(..., ge=-90, le=90, description="Latitude must be between -90 and 90."),
    longitude: float = Query(
        ..., ge=-180, le=180, description="Longitude must be between -180 and 180."
    ),
    days: int = Query(..., ge=1, le=7, description="Number of days (1-7)."),
    client: httpx.AsyncClient = Depends(get_http_client),
) -> ForecastData:
    """Retrieves and normalizes the multi-day weather forecast."""
    try:
        response = await client.get(
            settings.open_meteo_base_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "daily": "temperature_2m_max,wind_speed_10m_max",
                "forecast_days": days,
            },
        )
        response.raise_for_status()
        data = response.json()

        daily = data.get("daily") or {}
        dates = daily.get("time") or []
        temperatures = daily.get("temperature_2m_max") or []
        wind_speeds = daily.get("wind_speed_10m_max") or []
        if len(dates) < days or len(temperatures) < days or len(wind_speeds) < days:
            raise ValueError("Forecast response did not include the requested number of days.")

        forecast_days = [
            ForecastDay(
                date=dates[day_index],
                temperature=temperatures[day_index],
                wind_speed=wind_speeds[day_index],
                source="open-meteo",
            )
            for day_index in range(days)
        ]
        return ForecastData(days=forecast_days, source="open-meteo")
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code,
            detail=f"External API error: {e.response.status_code}",
        ) from e
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=503,
            detail="External API connection failed or timed out.",
        ) from e
    except (KeyError, ValueError, TypeError) as e:
        raise HTTPException(status_code=500, detail=f"Data normalization error: {e}") from e
