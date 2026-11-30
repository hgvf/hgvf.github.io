#!/usr/bin/env python3
"""Build blind-chart/config/tickers.json — the autocomplete index for the「最新行情」tab.

Sources (all public, no key):
  TW  TWSE openapi STOCK_DAY_ALL (上市, .TW) + TPEx openapi mainboard quotes (上櫃, .TWO)
  US  nasdaqtrader.com symbol directory (nasdaqlisted + otherlisted)
  JP  JPX listed issues (data_e.xlsx, English names, .T)
  KR  KRX KIND corp list (KOSPI .KS / KOSDAQ .KQ) — best effort, skipped if unreachable

Output: { "updated": "YYYY-MM-DD", "markets": {...counts}, "t": [[code, name, market, yahooSuffix], ...] }
A market that fails to download keeps its previous entries (if an old file exists).

  pip install openpyxl
  python blind-chart/tools/build_tickers.py [--out blind-chart/config/tickers.json]
"""
import argparse, csv, datetime, io, json, os, re, sys, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (compatible; blind-chart-ticker-index/1.0)'}


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# ── name shortening ──
US_NOISE = re.compile(
    r'\s*(-|–)?\s*(Class [A-Z]( Common| Ordinary)?( Stock| Shares)?|Common Stock|Common Shares|Ordinary Shares|'
    r'American Depositary Shares.*|ADS.*|Depositary Shares.*|Units?\b.*|Warrants?\b.*|Rights?\b.*|'
    r'Subordinate Voting Shares|Shares of Beneficial Interest|Capital Stock)\s*$', re.I)
CORP = re.compile(r',?\s*\b(Inc|Incorporated|Corp|Corporation|Co|Company|Ltd|Limited|plc|PLC|N\.V|S\.A|AG|SE|L\.P|LP|Holdings?)\b\.?', re.I)


def short_us(name):
    n = name.strip()
    for _ in range(3):
        n2 = US_NOISE.sub('', n).strip(' ,-')
        if n2 == n:
            break
        n = n2
    n = CORP.sub('', n).strip(' ,.-')
    n = re.sub(r'\s+New$', '', n)
    n = re.sub(r'\s{2,}', ' ', n)
    return n[:40] or name[:40]


def short_jp(name):
    n = CORP.sub('', name).strip(' ,.-')
    return re.sub(r'\s{2,}', ' ', n)[:40] or name[:40]


# ── markets ──
TW_CODE = re.compile(r'^(\d{4}|00\d{2,4}[A-Z]?)$')     # 普通股 4 碼 + ETF 00xxx；排除權證等 6 碼


def tw():
    out = []
    for row in json.loads(get('https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL')):
        c = (row.get('Code') or '').strip()
        if TW_CODE.match(c):
            out.append([c, (row.get('Name') or '').strip(), 'TW', '.TW'])
    seen = {x[0] for x in out}
    for row in json.loads(get('https://www.tpex.org.tw/openapi/v1/tpex_mainboard_daily_close_quotes', 120)):
        c = (row.get('SecuritiesCompanyCode') or '').strip()
        if TW_CODE.match(c) and c not in seen:
            seen.add(c)
            out.append([c, (row.get('CompanyName') or '').strip(), 'TW', '.TWO'])
    return out


def us():
    out, seen = [], set()

    def rows(url):
        txt = get(url).decode('utf-8', 'replace')
        return [r for r in csv.DictReader(io.StringIO(txt), delimiter='|') if not (r.get(next(iter(r))) or '').startswith('File Creation')]

    for r in rows('https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt'):
        s = (r.get('Symbol') or '').strip()
        if not s or r.get('Test Issue') == 'Y' or r.get('NextShares') == 'Y':
            continue
        if s not in seen:
            seen.add(s)
            out.append([s, short_us(r.get('Security Name') or ''), 'US', ''])
    for r in rows('https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt'):
        s = (r.get('ACT Symbol') or '').strip()
        if not s or r.get('Test Issue') == 'Y':
            continue
        s = s.replace('.', '-')               # BRK.B → BRK-B（Yahoo 寫法）
        if re.search(r'[$=^]', s):            # 特別股 / 權證等奇怪代號
            continue
        if s not in seen:
            seen.add(s)
            out.append([s, short_us(r.get('Security Name') or ''), 'US', ''])
    return out


def jp():
    import openpyxl
    data = get('https://www.jpx.co.jp/english/markets/statistics-equities/misc/tvdivq0000001vg2-att/data_e.xlsx', 120)
    ws = openpyxl.load_workbook(io.BytesIO(data), read_only=True).active
    out = []
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i == 0 or not r or r[1] is None:
            continue
        code = str(r[1]).strip()
        if code.endswith('.0'):
            code = code[:-2]
        section = str(r[3] or '')
        if 'PRO' in section.upper():          # TOKYO PRO Market：流動性太低
            continue
        out.append([code, short_jp(str(r[2] or '')), 'JP', '.T'])
    return out


def kr():
    out = []
    for mkt, suffix in (('stockMkt', '.KS'), ('kosdaqMkt', '.KQ')):
        html = get(f'https://kind.krx.co.kr/corpgeneral/corpList.do?method=download&marketType={mkt}', 120).decode('euc-kr', 'replace')
        for tr in re.findall(r'<tr>(.*?)</tr>', html, re.S)[1:]:
            tds = [re.sub(r'<[^>]+>', '', x).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
            if len(tds) < 3:
                continue
            name = tds[0]
            code = next((x for x in tds[1:4] if re.fullmatch(r'\d{6}', x)), None)
            if code:
                out.append([code, name[:40], 'KR', suffix])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(os.path.dirname(__file__), '..', 'config', 'tickers.json'))
    ap.add_argument('--only', default='TW,US,JP,KR')
    a = ap.parse_args()
    old = {}
    if os.path.exists(a.out):
        try:
            for row in json.load(open(a.out, encoding='utf-8'))['t']:
                old.setdefault(row[2], []).append(row)
        except Exception:
            pass
    fns = {'TW': tw, 'US': us, 'JP': jp, 'KR': kr}
    allrows, counts, failed = [], {}, []
    for m, fn in fns.items():
        rows = None
        if m in a.only.split(','):
            try:
                rows = fn()
                if len(rows) < 50:
                    raise RuntimeError(f'only {len(rows)} rows')
            except Exception as e:  # keep previous rows on failure
                print(f'[{m}] failed: {e}', file=sys.stderr)
                failed.append(m)
                rows = None
        if rows is None:
            rows = old.get(m, [])
        rows.sort(key=lambda r: r[0])
        counts[m] = len(rows)
        allrows += rows
        print(f'[{m}] {len(rows)}', file=sys.stderr)
    doc = {'updated': datetime.date.today().isoformat(), 'markets': counts, 't': allrows}
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'))
    print(f'wrote {a.out} ({os.path.getsize(a.out) // 1024} KB){" · failed: " + ",".join(failed) if failed else ""}', file=sys.stderr)


if __name__ == '__main__':
    main()
