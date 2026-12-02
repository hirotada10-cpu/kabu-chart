"""symbols.txt の銘柄の日足を取得して data/ に JSON で保存する。

データ元: Yahoo!ファイナンス(yfinance 経由の非公式な取得)。個人利用の範囲で使ってください。
取得に失敗した銘柄は前回のファイルをそのまま残します。
"""
import json
import pathlib
import sys
import time
from datetime import datetime, timedelta, timezone

import yfinance as yf

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
JST = timezone(timedelta(hours=9))


def load_symbols():
    out = []
    for line in (ROOT / "symbols.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        code = parts[0].upper().removesuffix(".T")
        name = parts[1].strip() if len(parts) > 1 else code
        out.append((code, name))
    return out


def fetch(code):
    df = None
    for attempt in range(3):
        try:
            df = yf.Ticker(f"{code}.T").history(period="10y", interval="1d", auto_adjust=False)
            if df is not None and not df.empty:
                break
        except Exception as e:  # noqa: BLE001
            print(f"  {code}: 試行{attempt + 1}回目失敗: {e}", file=sys.stderr)
        time.sleep(3 * (attempt + 1))
    if df is None or df.empty:
        return None
    bars = []
    for idx, row in df.iterrows():
        o, h, l, c, v = (row.get(k) for k in ("Open", "High", "Low", "Close", "Volume"))
        if any(x is None or x != x for x in (o, h, l, c)):  # NaN を除く
            continue
        bars.append([idx.strftime("%Y-%m-%d"), round(float(o), 2), round(float(h), 2),
                     round(float(l), 2), round(float(c), 2), int(v or 0)])
    return bars


def main():
    DATA.mkdir(exist_ok=True)
    now = datetime.now(JST).strftime("%Y-%m-%d %H:%M")
    index = []
    failed = []
    for code, name in load_symbols():
        path = DATA / f"{code}.json"
        bars = fetch(code)
        if bars:
            path.write_text(json.dumps({"code": code, "name": name, "updated": now, "bars": bars},
                                       ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            print(f"{code} {name}: {len(bars)}日分 (最終 {bars[-1][0]})")
        else:
            failed.append(code)
            print(f"{code} {name}: 取得できず。前回のデータを残します", file=sys.stderr)
        if path.exists():
            d = json.loads(path.read_text(encoding="utf-8"))
            b = d["bars"]
            index.append({"code": code, "name": name, "date": b[-1][0], "close": b[-1][4],
                          "prev": b[-2][4] if len(b) > 1 else None, "n": len(b)})
        time.sleep(1.5)
    (DATA / "index.json").write_text(json.dumps({"updated": now, "symbols": index, "failed": failed},
                                                ensure_ascii=False, indent=1), encoding="utf-8")
    if not index:
        sys.exit("1銘柄も取得できませんでした")


if __name__ == "__main__":
    main()
