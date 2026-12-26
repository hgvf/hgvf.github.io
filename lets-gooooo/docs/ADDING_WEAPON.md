# 新增武器說明書

1. 到[武器資料庫](https://hgvf.github.io/lets-gooooo/weapons/index.html)按「＋ 新增武器」，填名稱、選分類。
2. 按「複製指令」。指令已列出該分類**全部必填規格**與可用的出處，貼給能上網的 agent。
3. 把 JSON 貼回「2 貼上 JSON」按「檢查」。缺的規格會一項一項列出。
4. 登入後按「儲存」。

補齊既有資料：打開該項目，按「請 agent 補齊」，指令會帶上目前缺的欄位。

## 三種狀態

| 狀態 | 意思 |
|---|---|
| 展示用 `demo` | 從 demo 搬來，未逐一查核。不能用來新增 |
| 草稿 `draft` | 有些規格還沒處理 |
| 已查齊 `verified` | 每項規格都有數值與出處、註明不適用的理由，或註明查過哪裡仍找不到 |

「已查齊」由程式判定，少一項都存不進去。

## 看規格與缺口

```bash
node lets-gooooo/tools/lets.mjs spec          # 所有分類
node lets-gooooo/tools/lets.mjs spec radar    # 雷達要查什麼
node lets-gooooo/tools/lets.mjs spec sub ssp  # AIP 潛艦要查什麼（含用途專屬欄位）
node lets-gooooo/tools/lets.mjs spec ship single   # 單一艘艦要查什麼
node lets-gooooo/tools/lets.mjs gaps          # 每一項還缺什麼
```

## 分類要選到「用途」

同類比較、性能 PR 與排行只跟**同用途**的比，所以每一筆都要填 `role`（加油機、海上巡邏／反潛機、驅逐艦、區域防空飛彈…）。戰鬥機還要填 `generation`（第幾代）並附出處，不同世代不會排在一起。

可選的用途寫在 `data/spec/weapon-spec.json` 每個分類的 `roles`，也可以用 `lets.mjs spec aircraft` 查。清單裡沒有的，加一行 `"代號": {"zh": "名稱"}` 再跑 `build`；要分世代的加 `"gen": [1, 2, …]`。

## 廠商

網站會從 `maker` 與 `suppliers` 認出公司，做成可以點的廠商頁，列出那家的全部武器。公司表在 `data/spec/makers.json`：

| 欄位 | 內容 |
|---|---|
| `en`、`zh`、`country` | 名稱與國家 |
| `aliases` | 資料裡可能出現的其他寫法 |
| `into` | 現在屬於哪一家（填那家的代號） |
| `about`、`url`、`url_title` | 一句介紹與出處 |
| `products` | 還沒收錄、但要列出來的主要產品：`zh`、`en`、`category`、`role` |

表上沒有的公司也會有廠商頁，只是沒有介紹；`validate` 會提醒。武器收錄後，同名的 `products` 會自動不再列為「尚未收錄」。

## 國家與單位

「國家與單位」頁把所有武器依使用國、軍種、種類排好；從武器頁點廠商或國旗也會到同一份清單。

| 資料 | 寫在哪裡 |
|---|---|
| 哪些國家使用 | 武器的 `countries` |
| 該國哪些單位使用 | 武器的 `branches`，例如 `{"JP": ["navy"]}`；沒寫就依分類歸類 |
| 單位名稱、地區、各分類的預設軍種 | `data/spec/weapon-spec.json` 的 `branches` |

網址可以直接指到單位：`weapons/index.html#org-JP-navy`。

## 搭載元件與彈藥

頁面右側的清單來自 `equip`。每個分類有哪些欄位、怎麼分組，寫在 `data/spec/weapon-spec.json` 的 `equip`、`equip_groups` 與各分類的 `equip`；某個用途本來就沒有的欄位列在 `equip_omit`；規格表裡不適用的（例如補給艦的飛彈管數）列在 `omit`。

每一格不是「有哪些」就是「沒有」（附來源）或「查不到」（附查過哪裡），三種寫法與範例在 `skills/lets-weapon-json/SKILL.md` 的「搭載元件與彈藥」。兩件武器的關聯寫在其中一邊就好，另一邊的頁面會自動帶出來。

規格表裡的引擎、雷達、武裝這類欄位在規格檔有 `from`，會直接顯示 `equip` 對應格的內容，不用寫兩次。

## 獨有設計

`signature` 只寫這件武器自己獨有、最關鍵的設計，例如 X 形尾舵、三體船身、雙反應爐。常見的做法不寫；沒有就不要加這一欄，不會算成缺漏。最多 3 項，每項要有出處。

```json
"signature": [{"name": "X 形尾舵", "text": "四片舵面呈 X 形，同時管深度與方向。", "src": "s1"}]
```

它會顯示在武器頁上方與目錄卡片，也能用名稱搜尋。

## 艦級要附逐艦名冊

艦級的 `ships` 要列出每個使用國的每一艘：艦名、舷號、狀態、所屬艦隊、母港、服役與除役日期。編制只寫來源載明的，查不到就留空。欄位與範例在 `skills/lets-weapon-json/SKILL.md` 的「艦艇：逐艦名冊與單艦」。

## 陸海空與飛彈部隊

飛機、直升機、無人機、戰車、火砲、防空系統與彈道飛彈要附 `units`（部隊編制）：部隊名稱、軍種、駐地、數量、狀態。欄位與範例在 skill 的「部隊編制」。

| 想加的東西 | 分類 |
|---|---|
| 戰車、裝甲車、自走防空車 | `vehicle` |
| 榴彈砲、自走砲、多管火箭、迫擊砲 | `artillery` |
| 步槍、狙擊槍、火箭筒等 | `infantry` |
| 地雷、水雷、工兵裝備 | `mine` |
| 整套防空系統（愛國者、天弓） | `airdefense`；單一飛彈用 `sam` |
| 神盾、迅聯等戰鬥系統 | `cms` |

用途（`role`）會多出專屬欄位：戰鬥機要填進氣道、頭盔瞄具、離軸發射；戰車要填主動防禦、反應裝甲與正面防護；AIP 潛艦要填燃料電池與充電方式。做好的範例：`type-212a`、`f-16c`、`m1a2-sepv3`、`aegis`。

要增加分類或必填規格，改 `data/spec/weapon-spec.json` 後跑 `build`，網站、指令與 skill 會一起更新。
