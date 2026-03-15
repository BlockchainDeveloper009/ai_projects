import os

class Settings:
    PROJECT_NAME: str = "py_server"
    ENV: str = os.getenv("ENV", "development")

settings = Settings()