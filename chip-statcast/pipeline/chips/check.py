"""跨來源核對：同一件事在不同來源裡的數字要對得起來。"""
from __future__ import annotations

import pandas as pd

from .store import Store


def check(store: Store) -> int:
    bad = 0

    def say(ok, name, detail):
        nonlocal bad
        bad += not ok
        print(f"{'OK  ' if ok else 'FAIL'}  {name}：{detail}")

    q = store.load("quotes")
    day = q["date"].max()
    q = q[q["date"] == day].set_index("code")
    got = {s: store.load(s) for s in ("insti", "hot", "branch", "margin", "sbl", "foreign")}
    dates = {s: (d["date"].max() if not d.empty else None) for s, d in got.items()}
    say(set(dates.values()) == {day}, "日期一致", f"行情 {day}，其他 {dates}")
    on = {s: d[d["date"] == day] for s, d in got.items()}

    # 行情表的漲跌起點 = 前一日收盤；次日參考價沒有除權息時應等於收盤
    tr = q[q["close"].notna()]
    say(((tr["low"] <= tr["close"]) & (tr["close"] <= tr["high"])).all(), "收盤在高低之間", f"{len(tr)} 檔有成交，{len(q) - len(tr)} 檔無成交")
    ex = tr[(tr["nref"] - tr["close"]).abs() > 0.005]
    say(len(ex) < 60, "次日參考價", f"{len(ex)} 檔與收盤不同（除權息）：" + "、".join(f"{c} {r.close}→{r.nref}" for c, r in ex.head(5).iterrows()))

    h = on["hot"]
    s = h.groupby("code")[["buy", "sell"]].sum() * 1000
    vol = q["vol"].reindex(s.index)
    r = (s.max(axis=1) / vol)
    say((r <= 1.02).all(), "券商買賣量 ≤ 個股成交量", f"{len(s)} 檔，前 10 大券商占成交量 {r.min():.0%}–{r.max():.0%}（中位 {r.median():.0%}）")
    n = h.groupby("broker").size().sort_values(ascending=False)
    print(f"      券商覆蓋：{len(n)} 家上榜，{(n >= 8).sum()} 家出現在 8 檔以上：" + "、".join(f"{b} {k}" for b, k in n.head(8).items()))

    i = on["insti"].set_index("code")
    v = q["vol"].reindex(i.index)
    over = (i["fb"] > v * 1.001) | (i["tb"] > v * 1.001)
    say(over.mean() < 0.01, "法人買進 ≤ 成交量", f"{len(i)} 檔有法人交易，{int(over.sum())} 檔超過（鉅額與盤後交易可能造成）")

    b = on["branch"]
    ratio = b["amt"].sum() * 1000 / (2 * q["amt"].sum())
    say(0.8 < ratio < 1.6, "分點金額合計 ≈ 2 × 市場成交金額", f"{b['amt'].sum() / 1e5:,.0f} 億 ÷ (2 × {q['amt'].sum() / 1e8:,.0f} 億) = {ratio:.2f}；分點含 ETF、權證，會略大於 1")

    for sid in ("margin", "sbl", "foreign"):
        c = on[sid]["code"].isin(q.index).mean()
        say(c > 0.97, f"{sid} 股票代號對得上行情表", f"{len(on[sid])} 檔，{c:.1%}")
    f = on["foreign"].set_index("code")
    j = pd.concat([f["issued"], q["shares"]], axis=1).dropna()
    same = ((j.iloc[:, 0] / j.iloc[:, 1] - 1).abs() < 0.01).mean()
    say(same > 0.9, "發行股數兩來源一致", f"{len(j)} 檔中 {same:.0%} 相差不到 1%；其餘定義不同，市值一律用行情表的股數")

    t = store.load("tdcc")
    td = t["date"].max()
    w = t[(t["date"] == td) & t["code"].isin(q.index)]
    p = w[w["level"] <= 15].groupby("code")["pct"].sum()
    say(((p - 100).abs() < 0.6).mean() > 0.97, "集保 15 級加總 ≈ 100%", f"{td}，上櫃 {len(p)} / {len(q)} 檔")
    x, y = store.load("index"), store.load("index_tr")
    say(set(x["date"]) == set(y["date"]), "指數與報酬指數日期一致", f"{x['date'].min()} – {x['date'].max()}，{len(x)} 天")
    st = store.load("staff")
    if not st.empty:
        m = b["code"].isin(st["code"]).mean()
        say(m > 0.9, "分點代號對得上營業員人數", f"{m:.1%}")
    return 1 if bad else 0
