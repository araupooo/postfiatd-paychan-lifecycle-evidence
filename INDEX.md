# Claim Index

Upstream pin: 0085a1ff885d6a446369cf73a4430f75af22be55
Format: claim | citation | exact source substring checked by verify_upstream.py | harness case

- C01 | src/xrpld/app/tx/detail/PayChan.cpp:170-220 | `temDST_IS_SRC` | create_self_destination
- C02 | src/xrpld/app/tx/detail/PayChan.cpp:170-220 | `temBAD_AMOUNT` | create_zero_amount
- C03 | src/xrpld/app/tx/detail/PayChan.cpp:200-270 | `lsfDisallowIncomingPayChan` | create_destination_refuses
- C04 | src/xrpld/app/tx/detail/PayChan.cpp:200-270 | `tecINSUFFICIENT_RESERVE` | create_insufficient_reserve
- C05 | src/xrpld/app/tx/detail/PayChan.cpp:200-340 | `tecEXPIRED` | create_expired_expiration
- C06 | src/xrpld/app/tx/detail/PayChan.cpp:250-340 | `sfSettleDelay` | create_success
- C07 | src/xrpld/app/tx/detail/PayChan.cpp:330-420 | `tecNO_PERMISSION` | fund_non_owner
- C08 | src/xrpld/app/tx/detail/PayChan.cpp:330-420 | `temBAD_EXPIRATION` | fund_past_expiration
- C09 | src/xrpld/app/tx/detail/PayChan.cpp:330-420 | `tecUNFUNDED` | fund_insufficient
- C10 | src/xrpld/app/tx/detail/PayChan.cpp:350-420 | `sfAmount` | fund_success
- C11 | src/xrpld/app/tx/detail/PayChan.cpp:490-618 | `sfBalance` | claim_equal_cumulative_replay
- C12 | src/xrpld/app/tx/detail/PayChan.cpp:490-618 | `tecUNFUNDED_PAYMENT` | claim_over_balance
- C13 | src/xrpld/app/tx/detail/PayChan.cpp:420-500 | `serializePayChanAuthorization` | claim_bad_signature
- C14 | src/xrpld/app/tx/detail/PayChan.cpp:420-520 | `sfPublicKey` | claim_third_party
- C15 | src/xrpld/app/tx/detail/PayChan.cpp:490-618 | `sfBalance` | claim_increment_only
- C16 | src/xrpld/app/tx/detail/PayChan.cpp:490-618 | `tfRenew` | claim_renew_clears_expiration
- C17 | src/xrpld/app/tx/detail/PayChan.cpp:490-618 | `tfClose` | claim_destination_close_settles
- C18 | src/xrpld/app/tx/detail/PayChan.cpp:490-618 | `sfSettleDelay` | claim_source_close_sets_expiration
- C19 | src/xrpld/app/tx/detail/PayChan.cpp:490-618 | `sfExpiration` | claim_post_expiry_settles
- C20 | src/xrpld/app/tx/detail/PayChan.cpp:28-170 | `closeChannel` | close_refunds_remainder_and_reserve

Artifacts: REPORT.md (assessment), INDEX.md (this file), harness.py (synthetic cases), verify_upstream.py (pinned citation verifier), logs/harness.log, logs/verify.log, logs/clean-rerun.log, MANIFEST.sha256.
