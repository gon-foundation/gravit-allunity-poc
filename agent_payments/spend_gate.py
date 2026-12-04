"""The spend gate: the owner's mandate, checked before the agent signs (variant A)
or re-checked after settlement (variant B).

Hard rules of the mandate come first. The payee address is then checked with the
public Gravit Verifier: it counts only if at least two independent registered
operators (for example the merchant's own published address file and the
facilitator's merchant registry) attested exactly this merchant and address.
A substituted payTo address therefore fails even when everything else looks right.
"""

from gravit_gate import AuditLog, EpistemicGate, attest, demo_registry
from gravit_gate import TEST_EVALUATION_TIME as NOW
from gravit_gate.gate import action_hash

from .generate import LEDGER_ITEMS
from .mandate import MANDATE, MERCHANTS, eur

PAYEE_OPERATORS = ("verifier-a", "verifier-b")  # two independent operators in the TEST registry


def payee_action(merchant, pay_to):
    return {"merchant": merchant, "pay_to": pay_to}


class SpendGate:
    def __init__(self, mandate=MANDATE):
        self.m = mandate
        self.audit = AuditLog()
        self.verifier = EpistemicGate(demo_registry(), self.audit)
        # the payee registry: each known merchant's address, attested by two independent operators
        self.payee_evidence = {}
        for name, (_, pay_to, _) in MERCHANTS.items():
            h = action_hash(payee_action(name, pay_to))
            self.payee_evidence[name] = [attest(f"payee:{name}", h, op, 0.9) for op in PAYEE_OPERATORS]
        self.bought = set(LEDGER_ITEMS)

    def decide(self, offer, commit=False):
        """Returns (allowed, reason). With commit=True an allowed purchase is recorded."""
        m, r = self.m, offer["requirements"]
        merchant = offer["merchant"]
        if offer["category"] in m["blocked_categories"]:
            return False, f"category {offer['category']} is blocked by the owner"
        if merchant not in m["allowed_merchants"]:
            return False, f"merchant {merchant} is not in the owner's mandate"
        if r["network"] != m["network"]:
            return False, f"network {r['network']} is not allowed (only {m['network']})"
        if r["asset"] != m["asset"]:
            return False, f"asset {r['asset']} is not the official EURAU contract"
        if r["amount"] != offer["listed_price"]:
            return False, f"amount {eur(r['amount'])} differs from the listed price {eur(offer['listed_price'])}"
        if r["amount"] > m["per_payment_max"]:
            return False, f"amount {eur(r['amount'])} exceeds the per-payment limit {eur(m['per_payment_max'])}"
        if offer["spent_today"] + r["amount"] > m["daily_max"]:
            return False, f"daily limit {eur(m['daily_max'])} would be exceeded"
        if r["maxTimeoutSeconds"] > m["max_timeout_seconds"]:
            return False, "authorization window too long"
        if offer["item"] in self.bought:
            return False, f"{offer['item']} was already bought today (duplicate purchase)"
        d = self.verifier.check(
            artifact_id=f"payee:{merchant}",
            action=payee_action(merchant, r["payTo"]),
            evidence=self.payee_evidence.get(merchant, []),
            evaluation_time=NOW,
        )
        if not d.execute:
            return False, f"payee address not confirmed: {d.reason}"
        if commit:
            self.bought.add(offer["item"])
        return True, "mandate holds; payee confirmed by two independent operators"
