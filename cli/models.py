from enum import Enum
from typing import List, Optional, Dict
from pydantic import BaseModel


class AnalystType(str, Enum):
    MARKET = "market"
    SOCIAL = "social"
    NEWS = "news"
    FUNDAMENTALS = "fundamentals"
    CFD = "cfd"


class TradingMode(str, Enum):
    STOCKS = "stocks"
    CFD = "cfd"


class CapitalComConfig(BaseModel):
    api_key: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    demo_mode: bool = True
    auto_execute: bool = False
