import unittest

from flightpurchaser.agent import AutoBookingAgent
from flightpurchaser.models import FlightSelection, Watch, WatchStatus
from flightpurchaser.providers import FakeBookingProvider, StaticPriceProvider
from flightpurchaser.storage import InMemoryStore


class AutoBookingAgentTests(unittest.TestCase):
    def _watch(self, *, target=250.0, auto_purchase=True):
        return Watch(
            user_id="u_123",
            selection=FlightSelection(
                source_url="https://google.com/flights/example",
                origin="JFK",
                destination="LAX",
                departure_date="2026-06-15",
                return_date=None,
                marketing_carrier="DL",
                flight_number="405",
            ),
            target_price_usd=target,
            auto_purchase_enabled=auto_purchase,
        )

    def test_books_when_price_below_target(self):
        store = InMemoryStore()
        agent = AutoBookingAgent(
            store=store,
            price_provider=StaticPriceProvider(current_price_usd=230.0),
            booking_provider=FakeBookingProvider(),
        )
        watch = self._watch(target=250.0, auto_purchase=True)
        agent.add_watch(watch)

        agent.run_monitor_cycle()

        saved = store.get_watch(watch.id)
        self.assertEqual(saved.status, WatchStatus.BOOKED)
        self.assertEqual(len(store.bookings), 1)
        self.assertEqual(len(store.purchase_attempts), 1)
        self.assertTrue(store.purchase_attempts[0].success)

    def test_does_not_book_when_auto_purchase_disabled(self):
        store = InMemoryStore()
        agent = AutoBookingAgent(
            store=store,
            price_provider=StaticPriceProvider(current_price_usd=230.0),
            booking_provider=FakeBookingProvider(),
        )
        watch = self._watch(target=250.0, auto_purchase=False)
        agent.add_watch(watch)

        agent.run_monitor_cycle()

        saved = store.get_watch(watch.id)
        self.assertEqual(saved.status, WatchStatus.ACTIVE)
        self.assertEqual(len(store.bookings), 0)
        self.assertEqual(len(store.purchase_attempts), 0)

    def test_marks_watch_failed_when_booking_provider_fails(self):
        store = InMemoryStore()
        agent = AutoBookingAgent(
            store=store,
            price_provider=StaticPriceProvider(current_price_usd=230.0),
            booking_provider=FakeBookingProvider(should_fail=True),
        )
        watch = self._watch(target=250.0, auto_purchase=True)
        agent.add_watch(watch)

        agent.run_monitor_cycle()

        saved = store.get_watch(watch.id)
        self.assertEqual(saved.status, WatchStatus.FAILED)
        self.assertEqual(len(store.bookings), 0)
        self.assertEqual(len(store.purchase_attempts), 1)
        self.assertFalse(store.purchase_attempts[0].success)


if __name__ == "__main__":
    unittest.main()
