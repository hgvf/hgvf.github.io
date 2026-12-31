#!/usr/bin/env python3
"""資料來源測試：抓最新一天、正規化、存檔，再做跨來源核對。

  python run.py fetch --store /tmp/cold     抓 config/sources.json 裡的每一個來源
  python run.py check --store /tmp/cold     不連網，核對已存的資料彼此對不對得起來
"""
import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chips import sources as S  # noqa: E402
from chips.check import check  # noqa: E402
from chips.store import Store  # noqa: E402


def fetch(store: Store) -> int:
    def one(sid):
        t0, log = time.time(), []
        try:
            body = S.download(sid, log=log)
            return sid, S.parse(sid, body), len(body), log, time.time() - t0, None
        except Exception as e:  # noqa: BLE001
            return sid, None, 0, log, time.time() - t0, e

    bad = 0
    print(f"{'來源':10s}{'狀態':6s}{'列數':>7s}{'KB':>7s}{'秒':>6s}{'重試':>4s}  資料日期")
    # 同時最多兩條連線：資料量小，沒必要給交易所的主機壓力
    with ThreadPoolExecutor(2) as ex:
        for sid, df, size, log, sec, err in ex.map(one, S.SOURCES):
            try:
                if err:
                    raise err
                store.save(sid, df)
                print(f"{sid:12s}OK    {len(df):7d}{size / 1024:8.0f}{sec:7.1f}{len(log):5d}   {df['date'].max() if len(df) else '—'}")
            except Exception as e:  # noqa: BLE001
                bad += S.SOURCES[sid]["required"]
                print(f"{sid:12s}{'FAIL' if S.SOURCES[sid]['required'] else 'skip'}  {e}")
            for m in log:
                print(f"            ↳ 重試：{m}")
    return 1 if bad else 0


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("cmd", choices=["fetch", "check"])
    a.add_argument("--store", required=True)
    x = a.parse_args()
    sys.exit((fetch if x.cmd == "fetch" else check)(Store(x.store)))
