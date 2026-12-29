"""Deterministic synthetic model of postfiatd PayChan rules.
Standard library only. No network, no real signing, no postfiatd process.
Authorization is a predicate over (channel, cumulative amount), mirroring
the cited serializePayChanAuthorization + verify step.
"""
RESERVE = 2000000
passed = 0
def check(name, cond):
    global passed
    assert cond, name
    passed += 1
    print('PASS', name)
class Chan:
    def __init__(self, src, dst, amount, settle=86400, exp=None):
        self.src, self.dst, self.amount = src, dst, amount
        self.balance, self.settle, self.exp = 0, settle, exp
        self.closed = False
def create(src_bal, src, dst, amount, now=1000, exp=None, cancel=None, dst_refuses=False, dst_exists=True):
    if src == dst: return 'temDST_IS_SRC'
    if amount <= 0: return 'temBAD_AMOUNT'
    if not dst_exists: return 'tecNO_DST'
    if dst_refuses: return 'tecNO_PERMISSION'
    if exp is not None and exp <= now: return 'tecEXPIRED'
    if cancel is not None and exp is not None and cancel <= exp: return 'temBAD_EXPIRATION'
    if src_bal < amount + RESERVE: return 'tecINSUFFICIENT_RESERVE'
    return Chan(src, dst, amount, exp=exp)
def fund(ch, who, amount, src_bal, now=1000, exp=None):
    if ch is None: return 'tecNO_TARGET'
    if who != ch.src: return 'tecNO_PERMISSION'
    if exp is not None and exp <= now: return 'temBAD_EXPIRATION'
    if amount <= 0: return 'temBAD_AMOUNT'
    if src_bal < amount: return 'tecUNFUNDED'
    ch.amount += amount
    if exp is not None and (ch.exp is None or exp > ch.exp): ch.exp = exp
    return 'tesSUCCESS'
def close(ch):
    refund = ch.amount - ch.balance
    ch.closed = True
    return refund
def claim(ch, who, cumulative, authorized, now=1000, renew=False, close_flag=False):
    if ch.closed: return ('tecNO_TARGET', 0)
    if cumulative is not None:
        if cumulative <= ch.balance: return ('tecBAD_AMOUNT', 0)
        if cumulative > ch.amount: return ('tecUNFUNDED_PAYMENT', 0)
        if who == ch.dst and not authorized: return ('temBAD_SIGNATURE', 0)
        if who not in (ch.src, ch.dst): return ('tecNO_PERMISSION', 0)
    if ch.exp is not None and now >= ch.exp:
        return ('tesSUCCESS_CLOSED_EXPIRED', close(ch))
    paid = 0
    if cumulative is not None:
        paid = cumulative - ch.balance
        ch.balance = cumulative
    if renew: ch.exp = None
    if close_flag and who == ch.dst:
        return ('tesSUCCESS_CLOSED', close(ch))
    if close_flag and who == ch.src and ch.exp is None:
        ch.exp = now + ch.settle
        return ('tesSUCCESS_EXPIRING', paid)
    return ('tesSUCCESS', paid)
def main():
    check('create_self_destination', create(10**9,'A','A',100)=='temDST_IS_SRC')
    check('create_zero_amount', create(10**9,'A','B',0)=='temBAD_AMOUNT')
    check('create_destination_refuses', create(10**9,'A','B',100,dst_refuses=True)=='tecNO_PERMISSION')
    check('create_missing_destination', create(10**9,'A','B',100,dst_exists=False)=='tecNO_DST')
    check('create_insufficient_reserve', create(100+RESERVE-1,'A','B',100)=='tecINSUFFICIENT_RESERVE')
    check('create_expired_expiration', create(10**9,'A','B',100,exp=999)=='tecEXPIRED')
    check('create_inverted_cancel_window', create(10**9,'A','B',100,exp=2000,cancel=2000)=='temBAD_EXPIRATION')
    ch = create(10**9,'A','B',1000)
    check('create_success', isinstance(ch,Chan) and ch.balance==0 and ch.amount==1000)
    check('fund_non_owner', fund(ch,'B',100,10**9)=='tecNO_PERMISSION')
    check('fund_missing_channel', fund(None,'A',100,10**9)=='tecNO_TARGET')
    check('fund_past_expiration', fund(ch,'A',100,10**9,exp=999)=='temBAD_EXPIRATION')
    check('fund_insufficient', fund(ch,'A',500,499)=='tecUNFUNDED')
    check('fund_success', fund(ch,'A',500,10**9)=='tesSUCCESS' and ch.amount==1500 and ch.balance==0)
    check('claim_bad_signature', claim(ch,'B',100,False)[0]=='temBAD_SIGNATURE')
    check('claim_third_party', claim(ch,'C',100,True)[0]=='tecNO_PERMISSION')
    check('claim_over_balance', claim(ch,'B',1501,True)[0]=='tecUNFUNDED_PAYMENT')
    r,p = claim(ch,'B',400,True); check('claim_increment_only', r=='tesSUCCESS' and p==400 and ch.balance==400)
    r,p = claim(ch,'B',650,True); check('claim_second_increment', p==250 and ch.balance==650)
    check('claim_equal_cumulative_replay', claim(ch,'B',650,True)[0]=='tecBAD_AMOUNT')
    r,p = claim(ch,'A',None,True,close_flag=True); check('claim_source_close_sets_expiration', r=='tesSUCCESS_EXPIRING' and ch.exp==1000+86400)
    r,p = claim(ch,'B',700,True,renew=True); check('claim_renew_clears_expiration', ch.exp is None and p==50)
    r,refund = claim(ch,'B',None,True,close_flag=True); check('claim_destination_close_settles', r=='tesSUCCESS_CLOSED' and refund==800 and ch.closed)
    ch2 = create(10**9,'A','B',1000,exp=2000); claim(ch2,'B',300,True)
    r,refund = claim(ch2,'B',900,True,now=2000); check('claim_post_expiry_settles', r=='tesSUCCESS_CLOSED_EXPIRED' and refund==700 and ch2.balance==300)
    ch3 = create(10**9,'A','B',1000); claim(ch3,'B',1000,True)
    check('close_refunds_remainder_and_reserve', close(ch3)==0 and ch3.closed)
    print('TOTAL', passed, 'passed, 0 failed')
if __name__ == '__main__':
    main()
