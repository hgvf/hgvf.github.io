"""不連網的測試：解析、日期、盤中防呆、授權白名單、冷資料倉。  python -m unittest discover -s tests"""
import datetime as dt
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chips import sources as S  # noqa: E402
from chips.store import Store  # noqa: E402

NIGHT = dt.datetime(2026, 12, 30, 22, 0, tzinfo=S.TAIPEI)
NOON = NIGHT.replace(hour=11)


def index_body(*days):
    return json.dumps([{"Date": d, "Open": "1", "High": "2", "Low": "1", "Close": "2", "Change": "1"} for d in days]).encode()


def hot_body(date="20261230", broker="甲", n=200):
    return json.dumps([{"Date": date, "StockRanking": "1", "SecuritiesCompanyCodeAndCompanyName": f"某公司({1000 + i})",
                        "SecuritiesFirmsRanking": "1", "SecuritiesFirmsCode": broker, "TotalPurchaseShares": "1,200", "TotalSellShares": "300"}
                       for i in range(n)]).encode()


class License(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(set(S.PARSERS), set(S.SOURCES))
        self.assertEqual(set(S.SOURCES), S.SNAPSHOT | S.SERIES | S.LATEST)
        for s in S.SOURCES.values():
            self.assertIsInstance(s["dataset"], int, s["id"])
            host = s["url"].split("/")[2]
            self.assertIn(host, {"www.tpex.org.tw", "openapi.twse.com.tw", "opendata.tdcc.com.tw"})
            if host == "www.tpex.org.tw":  # 只走 OpenAPI，不碰一般網頁
                self.assertTrue(s["url"].startswith("https://www.tpex.org.tw/openapi/v1/"))

    def test_unregistered_source_is_refused(self):
        with self.assertRaises(KeyError):
            S.download("bsr", tries=1)


class Parse(unittest.TestCase):
    def test_dates(self):
        for x in ("1151230", "115/12/30", "20261230", "2026-12-30"):
            self.assertEqual(S.roc(x), "2026-12-30")
        self.assertEqual(S.roc("990105"), "2010-01-05")
        with self.assertRaises(S.SourceError):
            S.roc("---")

    def test_intraday_rows_are_dropped(self):
        b = index_body("20261229", "20261230")
        self.assertEqual(list(S.parse("index", b, NOON)["date"]), ["2026-12-29"])
        self.assertEqual(len(S.parse("index", b, NIGHT)), 2)

    def test_future_date_fails(self):
        with self.assertRaises(S.SourceError):
            S.parse("index", index_body("20270101"), NIGHT)

    def test_missing_column_fails(self):
        with self.assertRaisesRegex(S.SourceError, "少了欄位"):
            S.parse("index", b'[{"Date":"20261230","Open":"1"}]', NIGHT)

    def test_truncated_snapshot_fails(self):
        with self.assertRaisesRegex(S.SourceError, "少於下限"):
            S.parse("hot", hot_body(n=50), NIGHT)

    def test_numbers(self):
        d = S.parse("hot", hot_body(), NIGHT)
        self.assertEqual(d["buy"].iloc[0], 1200)
        self.assertEqual(d["code"].iloc[0], "1000")

    def test_insti_totals_must_add_up(self):
        f, t = "ForeignInvestorsIncludeMainlandAreaInvestors-", "SecuritiesInvestmentTrustCompanies-"
        row = {"Date": "1151230", "SecuritiesCompanyCode": "6182", f + "TotalBuy": "10", f + "TotalSell": "4", t + "TotalBuy": "5",
               t + "TotalSell": "0", "Dealers-Difference": "-1", "TotalDifference": "10"}
        S.p_insti(json.dumps([row]).encode())
        with self.assertRaisesRegex(S.SourceError, "對不起來"):
            S.p_insti(json.dumps([row | {"TotalDifference": "99"}]).encode())


class Cold(unittest.TestCase):
    def test_idempotent_and_guarded(self):
        with tempfile.TemporaryDirectory() as d:
            st, x = Store(d), S.parse("hot", hot_body(), NIGHT)
            self.assertTrue(st.save("hot", x))
            self.assertFalse(st.save("hot", x))  # 重跑不會改檔
            self.assertEqual(st.days("hot"), ["2026-12-30"])
            with self.assertRaises(S.SourceError):
                st.save("hot", x.head(100))  # 殘缺的重抓不能蓋掉好檔
            self.assertEqual(len(st.load("hot")), 200)
            self.assertEqual(st.load("hot")["code"].iloc[0], "1000")

    def test_series_merge(self):
        with tempfile.TemporaryDirectory() as d:
            st = Store(d)
            st.save("index", S.parse("index", index_body("20261229"), NIGHT))
            st.save("index", S.parse("index", index_body("20261229", "20261230"), NIGHT))
            self.assertEqual(list(st.load("index")["date"]), ["2026-12-29", "2026-12-30"])


if __name__ == "__main__":
    unittest.main()
