# Let's gooooo — 設計紀錄

版本 1.0 · 2026-12-24 · 已實作

## 已決定

| 題目 | 決定 |
|---|---|
| 結構 | 一個入口、三個子站：戰例重播、武器資料庫、戰役地圖集（沿用 `war-atlas/`） |
| 每日推播 | 只在站內。每天三張，每站各一；台灣時間換日；週年日優先；過去與今天的牌不會變 |
| 戰例重播 | 依「謝菲爾德號戰例重播 SDD」與 demo。播放器改成吃資料，不寫死任何一場 |
| 武器資料庫 | 以「軍武裝備速查 SDD」為準。demo 資料標「展示用」，之後照規格重查 |
| 新增資料 | 兩站都有「新增」按鈕（指令＋貼 JSON），另有給 agent 的規格書 |
| 換圖 | 檔案放進 `art/` 對應路徑，跑 build 就換 |
| 工具 | Node，網站與 CLI 共用同一份檢查規則 `js/validate.js` |

## 資料怎麼流動

```
agent 找資料 ─→ JSON ─┬─→ 網站「新增」─→ Firestore ─→ 畫面立刻看得到
                      │                     └─ 每天同步 ─┐
                      └─→ lets.mjs import ──────────────┴─→ data/ ─→ build ─→ data/generated/
```

網站不會一次下載全部資料：清單、連結與同類比較用 `data/generated/weapon-index.json`（每筆一行的精簡版，欄位見 `js/store.js` 的 `lightWeapon`），打開某件武器才讀 `data/weapons/<id>.json`。首頁只讀 `portal.json` 和當天那一筆。新功能若要用到精簡版沒有的欄位，先等 `full(id)`，不要把欄位加回索引。

## 文件

| 要做的事 | 看哪裡 |
|---|---|
| 新增戰例 | `docs/ADDING_BATTLE.md`、`docs/battle-template.json` |
| 新增武器 | `docs/ADDING_WEAPON.md` |
| 換圖、動畫、3D 模型 | `docs/ART_GUIDE.md`、`art.html` |
| 給 agent | `AGENTS.md`、`../skills/lets-*` |

## 還沒做的

- 86 項武器都是展示用資料，還沒逐一查核；其中 22 項沒有重點數字，不會排進每日三張。
- 戰例目前只有謝菲爾德號。待新增的 4 場在 `data/spec/battle-backlog.json`，座標是概略位置。
- 武器清單待新增 9 項，在 `data/spec/backlog.json`。
