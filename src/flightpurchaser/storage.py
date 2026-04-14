from __future__ import annotations

from dataclasses import dataclass, field

from .models import BookingResult, PriceSnapshot, PurchaseAttempt, Watch


@dataclass
class InMemoryStore:
    watches: dict[str, Watch] = field(default_factory=dict)
    prices: list[PriceSnapshot] = field(default_factory=list)
    bookings: list[BookingResult] = field(default_factory=list)
    purchase_attempts: list[PurchaseAttempt] = field(default_factory=list)

    def save_watch(self, watch: Watch) -> Watch:
        self.watches[watch.id] = watch
        return watch

    def get_watch(self, watch_id: str) -> Watch:
        return self.watches[watch_id]

    def list_active_watches(self) -> list[Watch]:
        return [w for w in self.watches.values() if w.status == w.status.ACTIVE]

    def add_price(self, snapshot: PriceSnapshot) -> None:
        self.prices.append(snapshot)

    def add_booking(self, booking: BookingResult) -> None:
        self.bookings.append(booking)

    def add_purchase_attempt(self, attempt: PurchaseAttempt) -> None:
        self.purchase_attempts.append(attempt)
