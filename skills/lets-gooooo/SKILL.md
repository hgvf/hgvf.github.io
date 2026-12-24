---
name: lets-gooooo
description: Maintain the Let's gooooo section (lets-gooooo/) of hgvf.github.io — add or fix battles in 戰例重播, weapons in 武器資料庫, artwork, and the daily three. Use when working inside the repo and the user asks to add a battle or weapon, complete weapon specs, replace art, or change these pages.
---

# Let's gooooo（在 repo 裡工作）

| 要做的事 | 讀這份 |
|---|---|
| 新增戰例 | `skills/lets-battle-json/SKILL.md`（格式與查證規則） |
| 新增或補齊武器 | `skills/lets-weapon-json/SKILL.md` |
| 換圖、換動畫、3D 模型；**新增武器或戰例時補像素圖** | `lets-gooooo/docs/ART_GUIDE.md`（工具在 `lets-gooooo/tools/art/`） |
| 整場戰役 | `skills/war-atlas/SKILL.md`（另一個子站） |

## 流程

```bash
node lets-gooooo/tools/lets.mjs spec sam            # 這個分類要查哪些規格
node lets-gooooo/tools/lets.mjs gaps ssm            # 既有武器還缺什麼
node lets-gooooo/tools/lets.mjs import 新資料.json   # 檢查 → 寫進 data/ → 重建
node lets-gooooo/tools/lets.mjs validate            # 檢查全部
node lets-gooooo/tools/lets.mjs build               # 改了 data/ 或 art/ 之後
```

提交 `lets-gooooo/data`、`lets-gooooo/art` 與 `skills/lets-weapon-json/SKILL.md`（規格表會跟著重建）。

預覽：在 repo 根目錄 `python3 -m http.server`，開 `/lets-gooooo/replay/battle.html?id=<id>`，從頭播到尾，五個視角都看過，瀏覽器主控台不能有錯誤。

## 資料從哪來

- `data/weapons/<id>.json`、`data/battles/<id>.json`：一筆一檔，檔名等於 id。
- 網站「新增」按鈕寫進 Firestore `lets_weapons`、`lets_battles`，畫面立刻看得到；`sync_lets_gooooo.yml` 每天搬進 repo。
- 同一個 id 以 `revision` 較新的為準。改 repo 檔案時要更新 `revision`。
- `data/generated/` 全部由 build 產生，不手改。`daily.json` 過去與今天的牌不會變，不要刪掉重建。

## 程式在哪

| 檔案 | 作用 |
|---|---|
| `js/validate.js` | 唯一的檢查規則，網站、CLI、同步共用。改格式先改這裡，再改兩份 skill |
| `data/spec/weapon-spec.json` | 分類、必填規格、單位、出處黑名單。改完跑 build |
| `js/engine/` | 播放器：`core` 時間與航跡、`plots` 四個 2D 視角、`view3d`、`report`、`player` 介面、`drawings` 內建圖 |
| `replay/catalog.js`、`weapons/main.js`、`weapons/app.js`、`js/portal.js` | 四個頁面 |
| `js/art.js` | 換圖機制 |
| `data/spec/backlog.json`、`battle-backlog.json` | 「待新增」清單；同 id 的資料加入後自動消失 |

播放器裡不可以寫死某一場戰例；需要新的畫面元素時，加成資料欄位並寫進 `lets-battle-json`。
