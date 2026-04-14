# flightpurchaser

A personal-project starter for a flight monitoring + auto-purchase agent.

## What this prototype does

- Accepts an exact itinerary (e.g., parsed from a Google Flights URL by another component).
- Stores a watch with a target price and `auto_purchase_enabled` flag.
- Runs monitoring cycles against a price provider.
- Automatically attempts a booking when the observed price is at or below the target.
- Persists price snapshots, purchase attempts, and booking results in an in-memory store.

## Why this architecture

This focuses on the core autonomous decision loop:

1. Observe current price for exact itinerary.
2. Compare against user target and limits.
3. Execute purchase attempt via booking provider.
4. Record a complete audit trail.

The provider interfaces are intentionally small so you can later replace fakes with real integrations (e.g., Duffel/Amadeus/alerts).

## Quick start

Run tests:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Next steps

- Add a Google Flights URL parser service and validation.
- Persist to Postgres and enqueue monitor jobs in Redis.
- Add idempotency table + reconciliation worker.
- Add notification service for booking confirmation/failure.
- Replace fake providers with real APIs once account contracts are in place.
