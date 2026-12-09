"""Logging setup. One place, called by the app factory."""

import logging

from app.core.constants import LOG_FORMAT


def configure_logging(level: str) -> None:
    logging.basicConfig(level=level.upper(), format=LOG_FORMAT)
