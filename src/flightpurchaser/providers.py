from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from .models import BookingResult, FlightSelection


class PriceProvider(Protocol):
    name: str

    def get_price_usd(self, selection: FlightSelection) -> float:
        """Return latest bookable price for this exact itinerary."""


class BookingProvider(Protocol):
    name: str

    def book_exact_itinerary(
        self,
        *,
        selection: FlightSelection,
        offered_price_usd: float,
        user_payment_token: str,
        idempotency_key: str,
    ) -> BookingResult:
        """Book flight and return confirmation details."""


@dataclass
class StaticPriceProvider:
    """Deterministic provider for local development/testing."""

    name: str = "static-price"
    current_price_usd: float = 999.0

    def get_price_usd(self, selection: FlightSelection) -> float:  # noqa: ARG002
        return self.current_price_usd


@dataclass
class FakeBookingProvider:
    """Fake booking provider emulating external API behavior."""

    name: str = "fake-booking"
    should_fail: bool = False
    sequence: int = field(default=1000)

    def book_exact_itinerary(
        self,
        *,
        selection: FlightSelection,
        offered_price_usd: float,
        user_payment_token: str,
        idempotency_key: str,
    ) -> BookingResult:
        if self.should_fail:
            raise RuntimeError("Booking provider error: payment declined or inventory changed")
        if not user_payment_token.strip():
            raise ValueError("Missing payment token")
        self.sequence += 1
        confirmation = f"{selection.marketing_carrier}{self.sequence}-{idempotency_key[:6]}"
        return BookingResult(
            watch_id=idempotency_key,
            booked_price_usd=offered_price_usd,
            confirmation_code=confirmation,
            provider_name=self.name,
        )
