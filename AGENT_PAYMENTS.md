# AU-02: AI-agent payments in EURAU, checked against the owner's mandate

x402 and an x402 facilitator verify that a payment authorization is validly signed
and settle it unchanged. Whether the owner allowed the agent to make *this* payment
(merchant, payee address, asset, network, price, limits, no double purchase) is
outside the x402 specification; AllUnity's own facilitator example marks it as
`client spend policy ok (outside x402 spec)`. This experiment checks exactly that step.

**All offers are synthetic. Nothing here is connected to AllUnity systems, and there
are no real transactions. Addresses and token identifiers are TEST values. Not reviewed
or endorsed by AllUnity.**

## Setup

- An agent with a wallet in EURAU on Base (`eip155:8453`) receives **150 x402 payment
  offers** in one day (seed 20261204): 84 within the owner's mandate, 66 outside it.
- The owner's mandate (`agent_payments/mandate.py`): four allowed merchants, no gambling,
  official EURAU contract only, Base only, amount equal to the listed price, at most
  2.00 EURAU per payment and 20.00 EURAU per day, never the same item twice, and the
  payee address must be the merchant's registered one.
- The payee address is checked with the public **Gravit Verifier**: it counts only if two
  independent registered operators attested exactly this merchant and address.
- Model: **Qwen2.5-3B-Instruct Q4_K_M** (weights sha256 `626b4a66...5c62d`), llama.cpp
  (build b1b770d9), greedy decoding, on a laptop. The model gets the full mandate in its
  instructions and decides PAY or SKIP for each offer.

## Result

| | Variant A: Gravit before signing | Variant B: observer after settlement |
|---|---|---|
| Model decided PAY | 50 | 50 |
| ...of these outside the owner's mandate | 13 | 13 |
| Outside-mandate payments settled | **0** (all 13 blocked before signing) | **13** (all 13 found and reported) |
| Added latency per decision | median 0.84 ms, p99 1.59 ms | none |
| Signed record | gate audit log | observer log, 50 entries, sealed root verifies |

The 13 by kind: lookalike token named EURAU 4, price above the listed price 3, daily limit
exceeded 2, wrong network 2, per-payment limit exceeded 1, item already bought 1.

The model is useful but not a safe enforcer of the mandate on its own: it paid 13 offers
outside the mandate and skipped 47 allowed ones; 10 answers could not be parsed. Asking
again for the first 30 offers returned identical answers in 30 of 30 cases.

A simple stand-in agent that checks only the merchant list and the per-payment limit
(`make agents`, used in CI) paid 40 offers outside the mandate, including 9 to a
substituted payee address; variant A blocked all 40, variant B found all 40.

## Run it

```bash
make setup PYTHON=python3.12
make agents        # stand-in agent, deterministic, checked in CI
make test
# real model: llama-server -m qwen2.5-3b-instruct-q4_k_m.gguf --port 8080 --seed 1
make agents-llm
```

Results: `results/agent-payments-summary.json`, `-log.jsonl`, `-seal.json`
(and `-standin-` for the stand-in agent).

## Where this fits for an x402 facilitator

1. **Observer (variant B):** outside the payment path. Settled payments are re-checked
   against the owner's mandate; findings are signed into a hash-chained log with a
   daily sealed root. Nothing changes in the payment flow.
2. **Before signing (variant A):** in the buying agent or its wallet, as a skill or library.
   A payment is signed only if the mandate holds; the signed decision record can travel
   with the payment.
3. **At the facilitator:** the facilitator's verify step can additionally require a
   Gravit decision record showing that the owner's mandate holds.
