"""Domain enumerations."""

from __future__ import annotations

from enum import Enum


class Position(str, Enum):
    GOALKEEPER = "GK"
    DEFENDER = "DEF"
    MIDFIELDER = "MID"
    FORWARD = "FWD"


class WeatherType(str, Enum):
    CLEAR = "clear"
    CLOUDY = "cloudy"
    RAIN = "rain"
    HEAVY_RAIN = "heavy_rain"
    SNOW = "snow"
    WIND = "wind"


class MatchImportance(str, Enum):
    """How much is riding on the fixture — feeds the motivation feature."""

    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    DERBY = "derby"
    TITLE_DECIDER = "title_decider"
    RELEGATION_SIXPOINTER = "relegation_sixpointer"
