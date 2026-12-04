"""AU-02: AI-agent payments (x402, EURAU) checked against the owner's spending mandate.

x402 and the AllUnity facilitator verify that a payment authorization is validly
signed and settle it unchanged. Whether the owner allowed the agent to make this
exact payment (limits, merchants, payee address, asset) is outside the x402
specification ("client spend policy ... outside x402 spec"). This package checks
exactly that, in two variants:

  A  Gravit before signing: the agent's PAY is signed only if the spend gate allows it.
  B  Observer after settlement: everything settles as today; each payment is re-checked
     afterwards and the finding is signed into a hash-chained log with a sealed root.

All offers are synthetic. No connection to AllUnity systems; no real transactions.
"""
