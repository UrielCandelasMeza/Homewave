"""Get env variables and options for the development"""

import os
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    """Main configurations"""
    DATABASE_URL = os.getenv("DATABASE_URL", "posgresql://root:root@localhost:5432/bd")
    JWT_SECRET = os.getenv("JWT_SECRET", "secret")
    JWT_EXPIRES = 1                     # 1 hora
    JWT_COOKIE_SECURE = False
    JWT_COOKIE_DOMAIN = None

class DevelopmentConfig(BaseConfig):
    """Detailed configs for development"""
    ORIGIN = os.getenv("ORIGIN", "http://localhost:4321")
    JWT_COOKIE_SAMESITE = "Lax"

class ProductionConfig(BaseConfig):
    """Detailed configs for production"""
    ORIGIN = os.getenv("ORIGIN", "https://urielcandelas.com")
    JWT_EXPIRES = 1 * 24 * 30 * 2       # 2 meses
    JWT_COOKIE_SECURE = True
    JWT_COOKIE_SAMESITE = "Lax"
    JWT_COOKIE_DOMAIN = os.getenv("COOKIE_DOMAIN", "https://urielcandelas.com")

environments = {
    "development": DevelopmentConfig,
    "production": ProductionConfig
}


def get_config():
    """Return configurarion acording to .env file"""
    environment = os.getenv("ENVIRONMENT")
    if not environment:
        raise KeyError("La variable del entorno no esta definida")

    return environments.get(environment)
