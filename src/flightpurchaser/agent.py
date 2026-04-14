from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4

from .models import PriceSnapshot, PurchaseAttempt, Watch, WatchStatus
from .providers import BookingProvider, PriceProvider
from .storage import InMemoryStore


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


@dataclass
class AutoBookingAgent:
    store: InMemoryStore
    price_provider: PriceProvider
    booking_provider: BookingProvider

    def add_watch(self, watch: Watch) -> Watch:
        return self.store.save_watch(watch)

    def run_monitor_cycle(self) -> None:
        """Check each active watch and auto-purchase when trigger conditions are met."""
        for watch in self.store.list_active_watches():
            self._process_watch(watch)

    def _process_watch(self, watch: Watch) -> None:
        price = self.price_provider.get_price_usd(watch.selection)
        watch.last_checked_at = utc_now()
        watch.updated_at = utc_now()
        self.store.add_price(
            PriceSnapshot(
                watch_id=watch.id,
                observed_price_usd=price,
                provider_name=self.price_provider.name,
            )
        )

        should_book = watch.auto_purchase_enabled and price <= watch.target_price_usd
        if not should_book:
            self.store.save_watch(watch)
            return

        if watch.max_price_usd is not None and price > watch.max_price_usd:
            self.store.save_watch(watch)
            return

        self._purchase(watch=watch, offered_price_usd=price)

    def _purchase(self, *, watch: Watch, offered_price_usd: float) -> None:
        idempotency_key = f"{watch.id}:{uuid4()}"
        try:
            booking = self.booking_provider.book_exact_itinerary(
                selection=watch.selection,
                offered_price_usd=offered_price_usd,
                user_payment_token=f"user-token-{watch.user_id}",
                idempotency_key=idempotency_key,
            )
            booking.watch_id = watch.id
            self.store.add_booking(booking)
            self.store.add_purchase_attempt(
                PurchaseAttempt(
                    watch_id=watch.id,
                    requested_price_usd=offered_price_usd,
                    success=True,
                    message="Booking completed",
                    confirmation_code=booking.confirmation_code,
                )
            )
            watch.status = WatchStatus.BOOKED
            watch.updated_at = utc_now()
            self.store.save_watch(watch)
        except Exception as exc:  # noqa: BLE001
            self.store.add_purchase_attempt(
                PurchaseAttempt(
                    watch_id=watch.id,
                    requested_price_usd=offered_price_usd,
                    success=False,
                    message=str(exc),
                )
            )
            watch.status = WatchStatus.FAILED
            watch.updated_at = utc_now()
            self.store.save_watch(watch)
