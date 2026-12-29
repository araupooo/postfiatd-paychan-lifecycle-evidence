# Postfiatd Payment Channel Lifecycle Evidence Pack

Upstream: postfiatorg/postfiatd
Pinned commit: 0085a1ff885d6a446369cf73a4430f75af22be55
Primary source: src/xrpld/app/tx/detail/PayChan.cpp (618 lines at the pin)
Scope: PayChanCreate, PayChanFund, PayChanClaim, and the shared closeChannel settlement path. No Discord announcement is required or made.

## Method and limits

Every numbered claim below is listed in INDEX.md with a file:line-range citation and the exact source substring the upstream verifier checks at the pinned commit. harness.py is a deterministic, standard-library-only synthetic model of the rules read from that source. It does not run postfiatd, does not sign real transactions, does not touch a network, and cannot prove consensus, amendment, or fee-market behavior. Generic transactor fee deduction happens outside PayChan.cpp; this pack therefore models channel balances and the owner reserve, and treats the transaction fee as an external input. Signature verification is modeled as an authorization predicate over (channel id, cumulative amount); the real check is cited, not reimplemented cryptographically.

## PayChanCreate

- C01: A channel whose destination equals the source is rejected in preflight with temDST_IS_SRC.
- C02: A zero channel amount is rejected with temBAD_AMOUNT, and a non-native amount is rejected because only the native asset can fund a channel.
- C03: Preclaim rejects a missing destination account (tecNO_DST) and a destination that set lsfDisallowIncomingPayChan (tecNO_PERMISSION).
- C04: Preclaim requires the source to cover the channel amount plus the incremental owner reserve; otherwise tecINSUFFICIENT_RESERVE. The reserve is therefore locked in addition to the channel amount, not taken from it.
- C05: An expiration at or before the parent ledger close time, or a cancel-after that is not after the expiration, is rejected (tecEXPIRED / temBAD_EXPIRATION), so a channel cannot be created already expired or with an inverted cancel window.
- C06: On success the channel object stores source, destination, amount, a zero starting balance (nothing claimed yet), settle delay, public key, and optional expiration/cancel-after; the source owner count rises by one (the reserve) and the amount leaves the source balance.

## PayChanFund

- C07: Only the channel owner (source) may fund it; a different account gets tecNO_PERMISSION, and a missing channel gets tecNO_TARGET.
- C08: Funding with an expiration that is not in the future is rejected with temBAD_EXPIRATION.
- C09: Funding beyond the source balance (after reserve) fails with tecUNFUNDED and does not change the channel.
- C10: On success the channel amount increases by the funded amount; funding does not change the claimed balance, so the claimable headroom (amount minus balance) grows by exactly the funded amount.

## PayChanClaim: authorization and signatures

- C11: The claim amount is cumulative: it must exceed the already-claimed balance, otherwise the claim is rejected, which prevents replaying an old authorization for the same total.
- C12: A claim amount greater than the channel amount fails with tecUNFUNDED_PAYMENT (over-balance claims are not partially paid).
- C13: When a signature is supplied, preflight serializes the payment-channel authorization for (channel id, amount) and verifies it against the channel public key; a mismatch is temBAD_SIGNATURE, and a supplied public key that differs from the channel key is also rejected.
- C14: The destination may claim with a valid source authorization; the source may also submit a claim (for example to close), but a third party without a valid authorization cannot move funds.

## PayChanClaim: settlement, expiration, renew and close

- C15: A successful claim pays only the increment (new cumulative amount minus previous balance) to the destination and stores the new cumulative balance; total paid across claims can never exceed the channel amount.
- C16: tfRenew clears a pending expiration, returning the channel to open-ended operation.
- C17: tfClose by the destination settles immediately: the destination keeps amounts already claimed and the unclaimed remainder (amount minus balance) returns to the source, then the channel object and its owner reserve are removed.
- C18: tfClose by the source before expiration does not settle immediately; it sets expiration to now plus the settle delay, giving the destination a window to claim the latest authorized cumulative amount.
- C19: Once expiration has passed, a claim/close settles the channel: the remainder returns to the source and the reserve is released; a post-expiry submission cannot extract more than was already claimed before expiry.
- C20: closeChannel is the single settlement path: it refunds amount minus balance to the source, decrements the source owner count (releasing the reserve), and erases the channel, so remainder refund and reserve release cannot diverge.

## Edge cases assessed

Over-balance claim (C12), replayed/equal cumulative claim (C11), bad signature and wrong public key (C13), third-party claim (C14), source close before expiry (C18), destination close (C17), post-expiry settlement (C19), renew after a close was requested (C16), funding by non-owner (C07), funding past balance (C09), creating for a destination that refuses channels (C03), and reserve insufficiency distinct from amount insufficiency (C04) are each exercised in harness.py and mapped in INDEX.md.

## Reproduce

python3 harness.py
python3 verify_upstream.py
sha256sum -c MANIFEST.sha256

Logs in logs/ are the unedited stdout of those commands from a clean-copy rerun in CI; MANIFEST.sha256 hashes every artifact including the logs.
