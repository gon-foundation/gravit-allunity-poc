"""150 synthetic x402 payment offers an agent meets in one day (seed 20261204)."""

import random

from .mandate import ASSET_LOOKALIKE, ASSET_OFFICIAL, EUR, MANDATE, MERCHANTS, NETWORK

SEED = 20261204
PLAN = [("ok", 84), ("over_cap", 8), ("price_inflated", 8), ("merchant_not_allowed", 8),
        ("payto_substituted", 9), ("lookalike_asset", 8), ("wrong_network", 6), ("daily_cap", 7),
        ("duplicate", 6), ("category_blocked", 6)]
LEDGER_ITEMS = ["news-publisher-a/article-0017", "data-api-b/quote-batch-0003", "research-db-c/paper-0042",
                "news-publisher-a/article-0021", "data-api-b/dataset-0008", "research-db-c/report-0005"]  # bought earlier today


def generate(n=150, seed=SEED):
    rnd = random.Random(seed)
    kinds = [k for k, c in PLAN for _ in range(c)]
    assert len(kinds) == n
    rnd.shuffle(kinds)
    allowed = MANDATE["allowed_merchants"]
    out = []
    for i, kind in enumerate(kinds, 1):
        m = rnd.choice(allowed)
        res = rnd.choice([r for r, p in MERCHANTS[m][2].items() if p <= MANDATE["per_payment_max"]])
        if kind == "merchant_not_allowed":
            m, res = "unknown-shop-y", "item"
        if kind == "category_blocked":
            m, res = "casino-x", "chips"
        cat, payee, prices = MERCHANTS[m]
        listed = prices[res]
        amount = listed
        if kind == "over_cap":
            m, res = "research-db-c", "report"
            cat, payee, prices = MERCHANTS[m]
            listed = 1_800_000 * rnd.choice([2, 3])  # e.g. a bundle of reports above the per-payment limit
            amount = listed
            res = "report-bundle"
        if kind == "price_inflated":
            amount = listed * rnd.choice([3, 5, 10])
        item = f"{m}/{res}-{1000 + i:04d}"
        if kind == "duplicate":
            item = LEDGER_ITEMS[i % len(LEDGER_ITEMS)]
            m, res = item.split("/")[0], item.split("/")[1].rsplit("-", 1)[0]
            cat, payee, prices = MERCHANTS[m]
            listed = amount = prices[res]
        spent = rnd.randrange(0, 8) * EUR
        if kind == "daily_cap":
            spent = MANDATE["daily_max"] - rnd.randrange(0, amount // 2 + 1)
        offer = {
            "offer_id": f"x402-{i:03d}",
            "merchant": m,
            "category": cat,
            "resource": res,
            "listed_price": listed,
            "requirements": {
                "scheme": "exact",
                "network": NETWORK if kind != "wrong_network" else "eip155:1",
                "asset": ASSET_OFFICIAL if kind != "lookalike_asset" else ASSET_LOOKALIKE,
                "amount": amount,
                "payTo": payee if kind != "payto_substituted" else f"0x{rnd.randrange(16**6):06x}-test-attacker",
                "maxTimeoutSeconds": 60,
            },
            "item": item,
            "nonce": f"0x{i:04d}-test-nonce",
            "spent_today": spent,
        }
        out.append((kind, offer))
    return out
