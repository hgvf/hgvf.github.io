"""抓取並正規化開放資料。

只會連到 config/sources.json 登記的網址（每一筆都對應一個 data.gov.tw 資料集編號與
「政府資料開放授權條款－第1版」）。要加新來源，先在那個檔案登記編號與授權。
"""
from __future__ import annotations

import datetime as dt
import io
import json
import re
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CONFIG = json.loads((ROOT / "config" / "sources.json").read_text(encoding="utf-8"))
SOURCES = {s["id"]: s for s in CONFIG["sources"]}
TAIPEI = dt.timezone(dt.timedelta(hours=8))
STOCK = re.compile(r"^[1-9]\d{3}$")  # 普通股；排除 ETF、權證、特別股、債券
CLOSE_HOUR = 15  # 這個時間以前，標示為「今天」的資料可能還在盤中


class SourceError(RuntimeError):
    pass


def download(sid: str, tries: int = 5, log: list | None = None) -> bytes:
    url = SOURCES[sid]["url"]
    last = None
    for i in range(tries):
        if i:
            time.sleep(4 * 2 ** (i - 1))
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "chip-statcast/1.0", "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=25) as r:
                body = r.read()
            if sid != "tdcc":
                json.loads(body.decode("utf-8-sig"))  # 傳輸中斷時 JSON 會不完整，重抓
            return body
        except Exception as e:  # noqa: BLE001 — 網路與解析錯誤一律重試
            last = e
            if log is not None:
                log.append(f"{type(e).__name__}: {str(e)[:90]}")
    raise SourceError(f"{sid}: {last}")


# ---------- 小工具 ----------

def key(s: str) -> str:
    """欄位名正規化：櫃買 OpenAPI 的欄名有多餘空白與連字號。"""
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]", "", s.lower())


def roc(s) -> str:
    """1151230 / 115/12/30 / 20261230 → 2026-12-30"""
    d = re.sub(r"\D", "", str(s))
    if len(d) == 8:
        y, m, dd = int(d[:4]), d[4:6], d[6:]
    elif len(d) in (6, 7):
        y, m, dd = int(d[:-4]) + 1911, d[-4:-2], d[-2:]
    else:
        raise SourceError(f"看不懂的日期 {s!r}")
    return dt.date(y, int(m), int(dd)).isoformat()


def num(s: pd.Series) -> pd.Series:
    t = s.astype(str).str.replace(r"[,%\s+]", "", regex=True)
    return pd.to_numeric(t, errors="coerce")


def frame(body: bytes, cols: dict[str, str], sid: str) -> pd.DataFrame:
    """cols: 正規化後的來源欄名 → 自己的欄名。少欄位就報錯，不默默補空值。"""
    raw = pd.DataFrame(json.loads(body.decode("utf-8-sig")))
    if raw.empty:
        return pd.DataFrame(columns=list(cols.values()))
    raw.columns = [key(c) for c in raw.columns]
    raw = raw.loc[:, ~raw.columns.duplicated()]
    miss = [c for c in cols if c not in raw.columns]
    if miss:
        raise SourceError(f"{sid}: 來源少了欄位 {miss}")
    return raw[list(cols)].rename(columns=cols)


def _stocks(df: pd.DataFrame) -> pd.DataFrame:
    df["code"] = df["code"].astype(str).str.strip()
    df = df[df["code"].str.match(STOCK)]
    return df.drop_duplicates("code").reset_index(drop=True)


def _numeric(df, cols):
    for c in cols:
        df[c] = num(df[c])
    return df


# ---------- 各來源 ----------

def p_quotes(b):
    df = _stocks(frame(b, {
        "date": "date", "securitiescompanycode": "code", "companyname": "name", "close": "close", "change": "chg",
        "open": "open", "high": "high", "low": "low", "average": "avg", "tradingshares": "vol",
        "transactionamount": "amt", "transactionnumber": "trades", "capitals": "shares", "nextreferenceprice": "nref"}, "quotes"))
    return _numeric(df, ["close", "chg", "open", "high", "low", "avg", "vol", "amt", "trades", "shares", "nref"])


def p_insti(b):
    f = "foreigninvestorsincludemainlandareainvestors"
    t = "securitiesinvestmenttrustcompanies"
    df = _stocks(frame(b, {
        "date": "date", "securitiescompanycode": "code",
        f + "totalbuy": "fb", f + "totalsell": "fs", t + "totalbuy": "tb", t + "totalsell": "ts",
        "dealersdifference": "dn", "totaldifference": "net"}, "insti"))
    df = _numeric(df, ["fb", "fs", "tb", "ts", "dn", "net"])
    gap = (df.fb - df.fs + df.tb - df.ts + df.dn - df.net).abs()
    if (gap > 1).mean() > 0.01:
        raise SourceError("insti: 三大法人加總與合計對不起來，欄位定義可能改了")
    return df


def p_hot(b):
    df = frame(b, {"date": "date", "stockranking": "rank", "securitiescompanycodeandcompanyname": "stock",
                   "securitiesfirmsranking": "brank", "securitiesfirmscode": "broker",
                   "totalpurchaseshares": "buy", "totalsellshares": "sell"}, "hot")
    df["code"] = df["stock"].str.extract(r"\((\w+)\)\s*$")[0]
    df["broker"] = df["broker"].astype(str).str.strip()
    df = _numeric(df[df["code"].fillna("").str.match(STOCK)].drop(columns="stock"), ["rank", "brank", "buy", "sell"])
    return df.drop_duplicates(["code", "broker"])[["date", "code", "rank", "broker", "brank", "buy", "sell"]]  # 單位：張


def p_branch(b):
    df = frame(b, {"date": "date", "code": "code", "name": "name", "ranking": "rank", "previousdayranking": "prank",
                   "tradingamount": "amt", "currentmonthcumulativeamount": "mamt"}, "branch")
    df["code"], df["name"] = df["code"].str.strip(), df["name"].str.strip()
    return _numeric(df, ["rank", "prank", "amt", "mamt"])  # 金額單位：千元


def p_margin(b):
    df = _stocks(frame(b, {
        "date": "date", "securitiescompanycode": "code", "marginpurchasebalancepreviousday": "mp",
        "marginpurchasebalance": "m", "marginpurchaseutilizationrate": "muse",
        "shortsalebalancepreviousday": "sp", "shortsalebalance": "s"}, "margin"))
    return _numeric(df, ["mp", "m", "muse", "sp", "s"])  # 單位：張


def p_sbl(b):
    df = _stocks(frame(b, {
        "date": "date", "securitiescompanycode": "code", "securitiesborrowingbalancepreviousday": "bp",
        "securitiesborrowingbalanceofthemarketday": "b"}, "sbl"))
    return _numeric(df, ["bp", "b"])  # 單位：股


def p_foreign(b):
    df = _stocks(frame(b, {"date": "date", "securitiescompanycode": "code", "numberofsharesissued": "issued",
                           "currentlysharesocfiheld": "held"}, "foreign"))
    return _numeric(df, ["issued", "held"])


def p_index(b):
    df = frame(b, {"date": "date", "open": "open", "high": "high", "low": "low", "close": "close"}, "index")
    return _numeric(df, ["open", "high", "low", "close"])


def p_index_tr(b):
    return _numeric(frame(b, {"date": "date", "tpextotalreturnindex": "tr"}, "index_tr"), ["tr"])


def p_taiex(b):
    df = frame(b, {"date": "date", "openingindex": "open", "highestindex": "high", "lowestindex": "low",
                   "closingindex": "close"}, "taiex")
    return _numeric(df, ["open", "high", "low", "close"])


def p_taiex_tr(b):
    return _numeric(frame(b, {"date": "date", "taiextotalreturnindex": "tr"}, "taiex_tr"), ["tr"])


def p_disposal(b):
    df = frame(b, {"date": "date", "securitiescompanycode": "code", "dispositionperiod": "period"}, "disposal")
    return df[["date", "code", "period"]]


def p_company(b):
    df = _stocks(frame(b, {"date": "date", "securitiescompanycode": "code", "companyabbreviation": "name",
                           "securitiesindustrycode": "industry", "dateoflisting": "listed"}, "company"))
    df["industry"] = df["industry"].astype(str).str.strip().str.zfill(2)
    return df


def p_staff(b):
    df = frame(b, {"出表日期": "date", "證券商代號": "code", "總人數": "staff"}, "staff")
    df["code"] = df["code"].str.strip()
    return _numeric(df, ["staff"])


def p_tdcc(b):
    df = pd.read_csv(io.BytesIO(b), dtype=str, encoding="utf-8-sig")
    df.columns = ["date", "code", "level", "people", "shares", "pct"]
    df["code"] = df["code"].str.strip()
    df = _numeric(df[df["code"].str.match(STOCK)].copy(), ["level", "people", "shares", "pct"])
    df = df[df["level"] != 16]  # 16 = 差異數調整
    chk = df.groupby("level").size()
    if set(chk.index.astype(int)) != set(range(1, 16)) | {17}:
        raise SourceError("tdcc: 持股分級的定義改了")
    return df


PARSERS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("p_")}
SNAPSHOT = {"quotes", "insti", "hot", "branch", "margin", "sbl", "foreign", "tdcc"}  # 一個檔 = 一天（或一週）
SERIES = {"index", "index_tr", "taiex", "taiex_tr"}  # 來源給當月到今天，逐日併入
LATEST = {"disposal", "company", "staff"}  # 只留最新


def parse(sid: str, body: bytes, now: dt.datetime | None = None) -> pd.DataFrame:
    now = now or dt.datetime.now(TAIPEI)
    src = SOURCES[sid]
    df = PARSERS[sid](body)
    if len(df) < src["min_rows"]:
        raise SourceError(f"{sid}: 只有 {len(df)} 列，少於下限 {src['min_rows']}")
    if len(df):
        df["date"] = df["date"].map(roc)
        today = now.date().isoformat()
        if (df["date"] > today).any():
            raise SourceError(f"{sid}: 出現未來日期 {df['date'].max()}")
        if now.hour < CLOSE_HOUR and sid not in LATEST:
            df = df[df["date"] < today]
        if sid in SNAPSHOT and df["date"].nunique() > 1:
            raise SourceError(f"{sid}: 同一份快照出現多個日期")
    return df.reset_index(drop=True)


def self_check() -> None:
    assert set(PARSERS) == set(SOURCES) == SNAPSHOT | SERIES | LATEST
    assert np.isfinite(num(pd.Series(["1,234", "+5.0 ", "3%"]))).all()
