from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    FINNHUB_API_KEY: str = "d2rafb9r01qlk22seu2gd2rafb9r01qlk22seu30"
    GEMINI_API_KEY: str = "AIzaSyCXCc_IaggEV3TNZlwojkkfG7lZAxmiPvs"

    class Config:
        # This allows loading variables from a .env file if you want to use one later
        env_file = ".env"

settings = Settings()
