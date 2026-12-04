from agent_payments.generate import PLAN, generate
from agent_payments.run import standin, variant_a, variant_b
from agent_payments.spend_gate import SpendGate


def test_every_violation_kind_is_refused_and_every_ok_offer_allowed():
    gate = SpendGate()
    for kind, offer in generate():
        allowed, reason = gate.decide(offer)
        assert allowed == (kind == "ok"), (kind, reason)


def test_plan_has_150_offers():
    assert sum(c for _, c in PLAN) == 150 == len(generate())


def test_substituted_payee_fails_in_the_verifier():
    gate = SpendGate()
    kind, offer = next(x for x in generate() if x[0] == "payto_substituted")
    allowed, reason = gate.decide(offer)
    assert not allowed and "payee address not confirmed" in reason


def test_variant_a_settles_no_violation_and_b_finds_all():
    offers = generate()
    a = variant_a(standin, offers)
    assert a["violations_settled"] == 0
    _, _, ok, b = variant_b(standin, offers)
    assert ok and b["outside_mandate_found"] == a["blocked_before_signing"]
