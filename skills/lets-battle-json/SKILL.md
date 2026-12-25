---
name: "lets-battle-json"
description: "Research one engagement (局部衝突、海空戰、單次交戰) for the user's 戰例重播 site and output exactly one importable JSON that replays it minute by minute — unit tracks, actions, loadouts, five views, after-action cards, report chart, and what sources disagree on. Use when the user gives a battle/engagement name for Let's gooooo or 戰例重播."
---

# 戰例重播 → 一個 JSON

交付物只有一個可以貼進網站「新增戰例」的 JSON。不要另外做網頁，也不要把 JSON 全文貼進對話，給檔案。

- 完整範例：<https://hgvf.github.io/lets-gooooo/data/battles/sheffield-1982.json>
- 最小範本（虛構內容，欄位齊全）：<https://hgvf.github.io/lets-gooooo/docs/battle-template.json>
- 武器與平台 id 清單：<https://hgvf.github.io/lets-gooooo/data/generated/weapon-ids.json>

## 步驟

1. **定範圍。** 一筆戰例是一次交戰（幾小時到幾天），不是整場戰役；整場戰役屬於「戰役地圖集」。
2. **查資料。** 使用者給的來源全部打開，再至少對照一個其他語言或不同性質的來源（官方戰史、調查報告、論文）。要找：每個事件的時刻與時區、位置座標、單位與番號、航向與高度、發射距離、掛載與剩餘、感測器狀態、天候、傷亡、損害經過。
3. **找出說法不一的地方**，寫進 `disputes`。不要替來源選邊。
4. **對武器 id。** 用到的武器、感測器、平台都要有 `ref`。清單裡沒有的，照 `lets-weapon-json` 規格一併新增，整包輸出 `{"battles":[…],"weapons":[…]}`。
5. **寫 JSON**，照下面的格式。
6. **檢查。** 有 repo：`node lets-gooooo/tools/lets.mjs validate 檔案.json`。沒有 repo：請使用者貼到網站按「檢查」與「預覽」，錯誤會指出欄位。
7. **交付**，並用幾句話說明：哪些位置或時間是推估的、哪些查不到、有哪些爭議。

## 不可以做的事

- 不編造時刻、座標、數字、出處。只列**實際打開過**的網址。
- 推估的位置、時間、高度，文字要寫「示意」「約」或「推算」。
- 不逐字抄來源；事實自己整理成短句。文字一律繁體中文（台灣用語），純文字，不放 HTML。
- 不寫戰術建議，只重播已發生的事。

## 時間與座標

- 時間是**分鐘數**，從 `date` 當天**當地** 00:00 起算，可以有小數（11:06:30 → 666.5），隔天繼續累加（隔天 02:00 → 1560）。
- `clock.utc_offset`：當地時區。來源若用 Z 時，先換算。
- 座標一律 `[經度, 緯度]`，西經、南緯為負。航跡點是 `[分鐘, 經度, 緯度, 高度 m]`，時間遞增。
- `bounds` 是 `[西, 東, 北, 南]`。畫面約 16:9，範圍取相近比例，兩側才不會留白。

## 必填

| 欄位 | 內容 |
|---|---|
| `schema` | `"lets-battle/1"` |
| `id` | 小寫英數與連字號，結尾放年份：`general-belgrano-1982`。發出後不改 |
| `status` | `draft`；所有區塊都齊全才填 `verified` |
| `revision` | ISO 時間；更新同一筆時要比原本新 |
| `title` `{zh,en}`、`date`、`war` `{id,zh,en}` | 同一場戰爭沿用既有 `war.id`（福克蘭：`falklands-war`） |
| `location` `{lat,lng,name}` | 目錄地圖上的點 |
| `summary`、`result` | 2–3 句、一句 |
| `clock` `{utc_offset,label}` | |
| `sides.a`、`sides.b`（可加 `n` 第三方） | `{zh,en,countries:["AR"]}`，**只放交戰方**，ISO 兩碼。已不存在的國家用 SU、YU、DD、CS、VD |
| `time` | `start`、`end`；其他見下 |
| `units` | 至少一個 |
| `events` | 至少 3 筆，照時間排 |
| `views.map` | 全域圖 |
| `sources` | `[{title,url}]` |

`time` 選填：`knots` `[[0,start],…,[1,end]]` 把進度條對到時間（關鍵段放慢、空檔壓縮；沒寫會依關鍵事件平均分配）、`duration_s`（1× 播完的秒數，預設 90）、`slowmo` `{from,to,rate}`、`segments` `[[進度, 標籤, 1=手機隱藏]]`、`idle_text`。

## 單位 `units.<代號>`

代號用小寫英數與底線。`kind`：`ship` `sub` `jet` `prop`（慢速機）`heli` `drone` `msl` `tank` `sam` `inf` `base`。

位置三選一：`pos` `[經,緯]`（可加 `moves` `[{t0,t1,to}]`）、`track`、`orbit` `{center,rx,ry,alt,t0,t1,deg_per_min,count}`。

| 欄位 | 內容 |
|---|---|
| `side` `zh` `en` `short` `ref` | `ref` 是武器資料庫 id |
| `states` | `[[分鐘, 狀態, 1=強調]]`，必填。`{s:666.5}` 會變成倒數秒數 |
| `loadout` | `[{w:"weapons 裡的代號", phases:[[分鐘,"×2"],[664,"0 · 已發射",1]]}]`。沒有武裝寫 `no_loadout:true` |
| `size` | 艦艇：`CV` `CG` `DD` `FF` `PC` `AUX` |
| `heading` | 靜止單位的艏向，正北 0、正東 90 |
| `drawing` | 外型圖代號：`type42 type22 county type21 rothesay hermes invincible superetendard seaharrier neptune kc130h am39 sub heli drone tank samsite inf base belgrano saar3 osa alvand platform reactor ifv t72 f15 f16 fck1 f14 intruder torpedo bomb antiship sabot`，沒寫會用該種類的通用圖 |
| `headings` | 選填 `[[分鐘,艦艏方位],…]`，船艦或潛艦會在重播中轉向；固定方位用 `heading` |
| `kind_zh` | 選填，圖例上的種類名稱（例如「主力戰車」），沒寫用該種類的通用名 |
| `label_map` `label_tac` `label_prof` `label_3d` | 各視角的標籤，可用 `{alt}` 帶入高度 |
| `star` `hit` `sunk` `list` `burn` | 主角、命中時刻、沉沒時刻、傾斜 `[起,迄]`、火勢 `[[分鐘,0–1]]` |

`weapons.<代號>`：`{zh,en,icon,ref,facts:[[項目,值,1=未對照來源]],links:[[文字,"sim-exocet-am39--sea-dart"]]}`。
`icon`：`msl sam gun cannon rad esm chaff tor heli jet tank sat boom ship skull`。

`drawings.<代號>`（選填）：`{label,view,base,points:{武器代號:[[x,y,"×1"]]}}`，把編號標在外型圖上（側視 400×112，俯視 400×130）。

## 事件與動作

- `events[]`：`{t,text,side,view,key,flash}`。`side` 是 `a` `b` `n` `hit`。`view` 讓畫面自動切過去；`key` 會在時間軸上畫點；`flash` 是畫面中央的大字。
- `actions[]`：`[分鐘, 單位代號, 短句]`，變成單位旁的對話氣泡。每句 12 字內。

## 視角 `views`

**`map` 全域圖、`tac` 戰術俯視**：`bounds`、`ground`（`sea` 預設／`land`）、`hide` `[單位]`、`bubbles` `[單位]`、`trail_from`、`no_trail`、`overlays[]`。

| overlay `k` | 欄位 |
|---|---|
| `label` | `at,text,size,anchor` |
| `circle` | `at,km,dash,fill,text,text_at:[−1~1,−1~1]` |
| `rings` | `at,nm:[10,20]` |
| `zone` | `lon:[西,東],lat,text` |
| `area`、`line` | `pts:[[經,緯]…],dash` |
| `ellipse`、`band` | `at,rx,ry,text`、`from,to,text` |
| `spot`、`icon` | `at,text`、`at,icon,size,text` |
| `tether` | `a,b` 兩個單位代號 |
| `north` | `at` |

共用：`side`（顏色）、`t:[出現,消失]`、`unit`（跟著單位走，取代 `at`）、`dx,dy`。

**`prof` 側視剖面**：`ref`（距離從它量起）、`range_nm`、`alt_max`、`units`、`far`、`alt_ticks`、`axis`；`antenna_m` 用來算雷達水平線，陸戰寫 `no_horizon:true`。`overlays`：`fog {alt:[低,高],text}`、`range {d:[近,遠],alt,text}`、`top {d,text}`、`vline {d,text}`、`alt {d,alt,text}`。 有潛艦時加 `depth_max`（公尺），海面以下會畫出來，`alt` 與 `alt_ticks` 用負值。陸戰可用 `unit:"km"`；`overlays` 的 `terrain {pts:[[距離,高度],…],text,at}` 畫稜線。`units` 裡的固定目標用 `label_prof`、`prof_dy`、`face_left` 調標籤與朝向。

**`v3` 3D**：`origin`、`ground`、`focus` `[[分鐘,單位]]`（鏡頭跟誰）、`bridge`、`trail` `{單位:分鐘}`、`rings`、`effects` `[{k:"flash"|"splash",t,at}]`、`note`。

**`hit` 命中特寫**（1000×520）：`unit`、`missile`、`impact` `[x,y]`、`approach` `{from,weapon,label,note}`、`title`、`subtitle`、`topview`、`fire` `[x,y,w,h]`（沒有起火寫 `false`）、`callout` `{at,lines}`、`chips` `[[命中後分鐘, 文字]]`、`before` `[[分鐘, 文字]]`（照時間排）、`notes` `[{t:[起,迄],at:[x,y],text,side}]`、`list` `{t0,t1,drop,deg,pivot}`、`sunk` `{title,note}`（沉沒時刻寫在單位的 `sunk`）、`labels` `[[x,y,文字]]`、`modules` `[[武器代號,x,y,w,h]]`。沒有這場的艦體圖時會用外型圖代替。 `mirror:true` 把外型左右翻轉（命中左舷時用）；`approach.straight:true` 讓來襲武器走直線（魚雷、炸彈、砲彈）。 `waterline` 是海面的 y（預設 330）：潛在水下的潛艦填小一點，例如 130。

沒有依據就**不要寫那個視角**，頁面會自動收掉分頁。

## 地形

`land`：陸地多邊形 `[[[經,緯]…]…]`，簡化輪廓即可；`water`：畫在陸地上的河湖；`places` `[{at,text,side}]`。全是外海寫 `land_none:true`。

## 其餘區塊

- `tiles` `[{icon,value,label,side}]`：頁首 4–6 個數字。
- `conditions` `[[項目,值]]`：天候、海象、能見度。只寫來源有講的。
- `forces` `[{side,title,sub,units:[單位代號],platforms:[{unit:代號,name,sub}]}]`。沒有出現在地圖上的平台用 `{ref:資料庫 id,kind,name,sub}`。
- `aar[]` 戰報卡片：`stats {items:[[值,說明,side]]}`、`bars {rows:[[標籤,[[寬%,side]],值]]}`、`people {total,parts:[[人數,標籤,side]]}`、`chain {steps,hot,sub}`。每張都有 `title`、可加 `note`。
- `report`：手繪風戰報圖。`title,subtitle,time_note,bounds,labels,circles,crosses,routes:[{unit|pts,from,to,side,dash}],legend,sequence:[{n,time,text,side,at,dx,dy,inset_only}],stamp:{at:[x,y],lines},foot`；`text_at` 是圓半徑的倍數。選填 `inset`（左下局部圖 `{title,bounds,rings,routes,notes,numbers}`）與 `profile`（下方剖面 `{title,max_nm,max_alt,lines:[{pts:[[nm,m]],side}],labels,axis}`），寫法照謝菲爾德號範例。 `legend_at:[x,y]` 移動圖例，預設在地圖下方中間，會蓋到交戰點時要改；`stamp` 同樣避開編號。左下兩格沒寫 `inset`／`profile` 時，自動放戰果與「為什麼」。
- `disputes` `[{topic,versions:[…]}]`：版本後面註明是誰的說法。查過確定沒有爭議才寫 `disputes_none:true`。

## 交出去之前

- [ ] 每個時刻都換算成當地時間，跨日有累加。
- [ ] 命中時刻 = 飛彈航跡最後一點 = 目標的 `hit` = 命中事件的 `t`。
- [ ] 飛彈航速合理：距離 ÷ 時間 ≈ 該型飛彈速度。
- [ ] 每個 `ref` 都在 id 清單裡，或一起附上新武器。
- [ ] 推估處都有「示意」「約」；爭議都進 `disputes`。
- [ ] 在網站預覽從頭播到尾。
