from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Configuration settings for the weather proxy service.
    
    These settings should ideally be loaded from environment variables.
    """
    # Base URL of the external weather API (Open-Meteo)
    open_meteo_base_url: str = Field(
        default="https://api.open-meteo.com/v1/forecast",
        description="The base URL for the external weather API."
    )
    
    # A default timeout for external requests
    request_timeout: float = Field(default=10.0, description="A default timeout for external requests.")

    model_config = SettingsConfigDict(frozen=True)

settings = Settings()
