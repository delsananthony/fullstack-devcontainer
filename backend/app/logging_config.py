import os
from logging.config import dictConfig


def setup_logging() -> None:
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "text": {
                    "format": "%(asctime)s %(levelname)-8s %(name)s: %(message)s",
                    "datefmt": "%Y-%m-%d %H:%M:%S",
                }
            },
            "handlers": {
                "console": {"class": "logging.StreamHandler", "formatter": "text"}
            },
            "root": {
                "handlers": ["console"],
                "level": os.getenv("LOG_LEVEL", "INFO").upper(),
            },
            "loggers": {
                # Send uvicorn's server messages through our format.
                "uvicorn": {"handlers": [], "propagate": True},
                # Replaced by RequestLoggingMiddleware.
                "uvicorn.access": {"handlers": [], "propagate": False},
            },
        }
    )
