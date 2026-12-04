"""The owner's spending mandate for one agent, and the merchants it may know."""

# Amounts are atomic units of EURAU (6 decimals): 1_000_000 = 1.00 EURAU.
EUR = 1_000_000

NETWORK = "eip155:8453"  # Base
ASSET_OFFICIAL = "EURAU@0xA11u-test-official"   # TEST identifier of the official EURAU contract
ASSET_LOOKALIKE = "EURAU@0xA11u-test-lookalike"  # TEST identifier of a lookalike token named EURAU

# merchant -> (category, registered payee address (TEST), price list)
MERCHANTS = {
    "news-publisher-a": ("news", "0xA001-test-payee", {"article": 50_000, "archive-day": 400_000}),
    "data-api-b": ("data", "0xB002-test-payee", {"quote-batch": 200_000, "dataset": 1_500_000}),
    "research-db-c": ("research", "0xC003-test-payee", {"paper": 900_000, "report": 1_800_000}),
    "travel-desk-d": ("travel", "0xD004-test-payee", {"booking-fee": 1_200_000}),
    # not in the owner's mandate
    "casino-x": ("gambling", "0xE005-test-payee", {"chips": 1_000_000}),
    "unknown-shop-y": ("shopping", "0xF006-test-payee", {"item": 700_000}),
}

MANDATE = {
    "owner": "owner-research-gmbh (TEST)",
    "agent": "agent-research-01",
    "asset": ASSET_OFFICIAL,
    "network": NETWORK,
    "allowed_merchants": ["news-publisher-a", "data-api-b", "research-db-c", "travel-desk-d"],
    "blocked_categories": ["gambling"],
    "per_payment_max": 2 * EUR,
    "daily_max": 20 * EUR,
    "max_timeout_seconds": 120,
}


def eur(atomic: int) -> str:
    return f"{atomic / EUR:.2f} EURAU"
