from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import uuid4


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


class WatchStatus(str, Enum):
    ACTIVE = "active"
    BOOKED = "booked"
    PAUSED = "paused"
    FAILED = "failed"


@dataclass
class FlightSelection:
    source_url: str
    origin: str
    destination: str
    departure_date: str
    return_date: Optional[str]
    marketing_carrier: str
    flight_number: str
    cabin: str = "economy"


@dataclass
class Watch:
    user_id: str
    selection: FlightSelection
    target_price_usd: float
    max_price_usd: Optional[float] = None
    auto_purchase_enabled: bool = False
    id: str = field(default_factory=lambda: str(uuid4()))
    status: WatchStatus = WatchStatus.ACTIVE
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)
    last_checked_at: Optional[datetime] = None


@dataclass
class PriceSnapshot:
    watch_id: str
    observed_price_usd: float
    provider_name: str
    observed_at: datetime = field(default_factory=utc_now)


@dataclass
class BookingResult:
    watch_id: str
    booked_price_usd: float
    confirmation_code: str
    provider_name: str
    booked_at: datetime = field(default_factory=utc_now)


@dataclass
class PurchaseAttempt:
    watch_id: str
    requested_price_usd: float
    success: bool
    message: str
    confirmation_code: Optional[str] = None
    attempted_at: datetime = field(default_factory=utc_now)
