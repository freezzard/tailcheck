import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from tailcheck.agent import risk_flags, fmt_usd, holder_stats, authority

def test_mint_authority_flag():
    info = {"data": {"attributes": {"mint_authority": "ABC", "freeze_authority": None}}}
    flags, _ = risk_flags(info, {"data": {"attributes": {}}}, {"data": []})
    assert any(f[0] == "HIGH" and "Mint authority" in f[1] for f in flags)

def test_clean_token_low():
    info = {"data": {"attributes": {"mint_authority": None, "freeze_authority": None}}}
    holders = {"data": {"attributes": {"distribution_percentage": {"top_10": 12.0}}}}
    pools = {"data": [{"attributes": {"reserve_in_usd": "250000"}}]}
    flags, liq = risk_flags(info, holders, pools)
    assert liq == 250000 and flags[0][0] == "LOW"

def test_fmt():
    assert fmt_usd(2_500_000) == "$2.50M"
    assert fmt_usd(None) == "n/a"
    assert fmt_usd(0.00000192865) == "$0.00000192865"

def test_holder_stats_from_list():
    holders = {"data": {"attributes": {"holders": [
        {"percentage": "30.0"}, {"percentage": "10.0"}, {"percentage": "5.0"}]}}}
    top1, top10 = holder_stats(holders)
    assert top1 == 30.0 and top10 == 45.0

def test_holder_concentration_flag():
    info = {"data": {"attributes": {"mint_authority": None, "freeze_authority": None}}}
    holders = {"data": {"attributes": {"holders": [
        {"percentage": str(20.0 - i)} for i in range(10)]}}}
    pools = {"data": [{"attributes": {"reserve_in_usd": "250000"}}]}
    flags, _ = risk_flags(info, holders, pools)
    assert any(f[0] == "MEDIUM" and "Top 10" in f[1] for f in flags)
