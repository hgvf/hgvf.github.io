"""冷資料倉：raw/<來源>/<年>/<日期>.csv.gz，加上 series/ 與 latest/。

純文字 gzip，不依賴資料庫；每天約 100 KB，放在 private repo 或獨立分支都可以。
gzip 的時間戳固定為 0，同樣的內容會得到同樣的檔案，重跑不會產生假的 commit。
"""
from __future__ import annotations

import gzip
import io
from pathlib import Path

import pandas as pd

from . import sources as S

TEXT = {"date": str, "code": str, "broker": str, "name": str, "industry": str, "listed": str, "period": str}


def _write(path: Path, df: pd.DataFrame) -> bool:
    data = df.to_csv(index=False, lineterminator="\n").encode()
    if path.exists() and gzip.decompress(path.read_bytes()) == data:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0, compresslevel=9) as g:
        g.write(data)
    path.write_bytes(buf.getvalue())
    return True


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=TEXT, keep_default_na=True)


class Store:
    def __init__(self, root: str | Path):
        self.root = Path(root)

    def save(self, sid: str, df: pd.DataFrame) -> bool:
        if df.empty:
            return False
        if sid in S.SERIES:
            p = self.root / "series" / f"{sid}.csv.gz"
            if p.exists():
                df = pd.concat([_read(p), df])
            return _write(p, df.drop_duplicates("date", keep="last").sort_values("date"))
        if sid in S.LATEST:
            return _write(self.root / "latest" / f"{sid}.csv.gz", df)
        d = df["date"].iloc[0]
        p = self.root / "raw" / sid / d[:4] / f"{d}.csv.gz"
        if p.exists() and len(df) < 0.9 * len(_read(p)):
            raise S.SourceError(f"{sid}: {d} 重抓的列數比已存的少一成以上，保留舊檔")
        return _write(p, df)

    def days(self, sid: str) -> list[str]:
        return sorted(p.name[:10] for p in (self.root / "raw" / sid).glob("*/*.csv.gz"))

    def load(self, sid: str) -> pd.DataFrame:
        if sid in S.SNAPSHOT:
            fs = sorted((self.root / "raw" / sid).glob("*/*.csv.gz"))
            return pd.concat([_read(f) for f in fs], ignore_index=True) if fs else pd.DataFrame()
        p = self.root / ("series" if sid in S.SERIES else "latest") / f"{sid}.csv.gz"
        return _read(p) if p.exists() else pd.DataFrame()
