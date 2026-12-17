# 🌦️ Weather Proxy Service

This service acts as a proxy for external weather APIs (currently Open-Meteo), providing a normalized and simplified interface for consumers.

## 🚀 Getting Started

### Prerequisites
*   Python 3.12+
*   The project directory structure must be initialized.

### Installation
1.  **Activate the virtual environment:**
    ```bash
    source .venv/bin/activate
    ```
2.  **Install dependencies:**
    *   *Note: Dependencies were installed automatically during project setup.*

### Running the Service
To run the application using Uvicorn:
```bash
uvicorn main:app --reload
```
The service will be accessible at `http://127.0.0.1:8000`.

## 💡 API Endpoints

All endpoints use HTTPX internally for external calls.

### 🔍 Health Check
`GET /health`
Returns: `{"status": "ok"}`

### 🌡️ Current Weather
`GET /weather?latitude={latitude}&longitude={longitude}`
Retrieves the current, normalized weather conditions.

**Parameters:**
*   `latitude` (float, required): Latitude of the location (-90 to 90).
*   `longitude` (float, required): Longitude of the location (-180 to 180).

**Response Example:**
```json
{
  "temperature": 28.4,
  "wind_speed": 12.1,
  "source": "open-meteo"
}
```

### 🗓️ Multi-Day Forecast
`GET /forecast?latitude={latitude}&longitude={longitude}&days={days}`
Retrieves a forecast for the specified number of days.

**Parameters:**
*   `latitude` (float, required): Latitude of the location (-90 to 90).
*   `longitude` (float, required): Longitude of the location (-180 to 180).
*   `days` (int, required): Number of days to forecast (1 to 7).

**Response Example:**
```json
{
  "days": [
    {
      "date": "2024-01-01",
      "temperature": 5.2,
      "wind_speed": 0.0,
      "source": "open-meteo"
    }
    // ... other days
  ],
  "source": "open-meteo"
}
```

## ⚙️ Configuration
Configuration, such as the external API base URL and request timeouts, is handled via the `settings` module, which is designed to read from environment variables.
