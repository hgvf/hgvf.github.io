---
name: "lets-weapon-json"
description: "Research one weapon, sensor or platform for the user's 武器資料庫 (軍武裝備速查) and output exactly one importable JSON with every spec its category requires, each with a source. Use when the user names a missile, gun, radar, ship, aircraft or other system to add or complete for Let's gooooo or 武器資料庫."
---

# 武器資料庫 → 一個 JSON

交付物只有一個可以貼進網站「新增武器」的 JSON。核心要求：**該分類列出的規格，一項都不能少。**

- 規格機器版：<https://hgvf.github.io/lets-gooooo/data/spec/weapon-spec.json>
- 已有的 id：<https://hgvf.github.io/lets-gooooo/data/generated/weapon-ids.json>

## 步驟

1. 查 id 清單。已經有就沿用同一個 `id`，補齊原資料；不要另開一筆。
2. 從最下方規格表選**一個** `category` 與 `role`，把共用欄位**加上該 `role` 多出來的欄位**列成清單，逐項去查（戰車有主動防禦與裝甲厚度，AIP 潛艦有燃料電池與充電方式）。
3. 至少看兩個獨立來源。數字不同時採官方，另一個寫進 `facts`，例如 `["射程的另一說法","130 km（SIPRI）","s2"]`。
4. 每項規格都要落在四種狀態之一：
   - 查到：`{"value":70,"src":"s1"}`。範圍或條件寫在 `text`：`{"value":50,"text":"50–70","src":"s1"}`，`value` 取保守值。
   - 查不到：`{"value":null,"searched":["navy.mil fact file","NavWeaps"]}`，**至少 2 個實際查過的地方**。英文條目沒有就看研製國語言的條目，常常寫得更細。
   - 不適用：`{"na":"潛射型沒有起飛滑跑"}`。只用在分類、年代或設計本來就不會有這一項；理由要看得出為什麼，不能拿來代替「查不到」。
   - 由搭載帶入：規格表註明「可由 `equip.…` 帶入」的欄位，`equip` 填了就不用再寫，頁面會自動顯示。留著空格反而會被擋。
5. 換算成規格表的單位。原文是英制時在 `text` 保留原值。
6. 檢查。有 repo：`node lets-gooooo/tools/lets.mjs validate 檔案.json`。沒有 repo：請使用者貼到網站按「檢查」。
7. 交付 JSON，並列出仍是 `null` 的欄位。

## 出處規則

| 可用 | 只能參考，不能當出處 | 不可用 |
|---|---|---|
| Wikidata、美國政府（navy.mil、CRS、DVIDS、NHHC）、日本防衛省、Wikipedia（取事實、自己寫）、Radartutorial、NavWeaps（附連結）、SIPRI、Designation-Systems、韓國 KOGL 第 1／2 類 | CSIS Missile Threat、NavSource、FAS、Haze Gray | GlobalSecurity、Army Recognition、Deagel、Naval Technology、RTX、Thales、cmano-db |

- 只列實際打開過的網址。不可用的網域，檢查會直接擋下。
- 不猜、不用「大概」。型號要對：改型的數字不可填進基本型。
- 只記公開的概略規格與歷史，不寫製造、改裝或規避防禦的方法。
- 文字一律繁體中文（台灣用語）、純文字、自己寫。

## 格式

```json
{
  "schema": "lets-weapon/1",
  "id": "rim-116-ram",
  "status": "verified",
  "revision": "2026-12-24T08:00:00Z",
  "kind": "munition",
  "category": "sam",
  "role": "point",
  "icon": "missile",
  "name": {"zh": "公羊飛彈", "en": "RIM-116 Rolling Airframe Missile"},
  "aliases": ["ram"],
  "year": 1992,
  "maker": "…",
  "countries": ["US", "DE"],
  "summary": "2–3 句：是什麼、強在哪、有名在哪。",
  "specs": {"range": {"value": 9, "src": "s1"}},
  "signature": [{"name": "獨有設計的名稱", "text": "一兩句說明它特別在哪", "src": "s1"}],
  "facts": [["項目", "說明", "s1"]],
  "kpi": [["射程", "9", "km", "s1"]],
  "variants": [{"name": "Block 1", "year": 1999, "note": "差異", "src": "s1"}],
  "usage": [{"text": "通常怎麼用", "src": "s1"}],
  "combat": [{"date": "1982-05-04", "conflict": "福克蘭戰爭", "who": "發射方", "result": "結果", "src": "s2"}],
  "guidance": [{"phase": "末段", "method": "紅外線", "note": "", "src": "s1"}],
  "equip": {
    "motor": [{"name": "固體火箭發動機", "src": "s1"}],
    "launcher": [{"name": "Mk 49 發射器", "note": "21 聯裝", "src": "s1"}],
    "platform": [{"id": "burke", "note": "", "src": "s1"}],
    "fuze": {"value": null, "searched": ["navy.mil fact file", "Designation-Systems"]}
  },
  "suppliers": [["子系統", "廠商", "s1"]],
  "sources": {"s1": {"type": "官方", "title": "頁面標題", "url": "https://…"}}
}
```

（上面的數值只示範格式，不要照抄。）

`signature` 選填，最多 3 項：只寫這件武器自己獨有的關鍵設計（X 形尾舵、三體船身、雙反應爐…）。同類都有的不算；沒有就整欄拿掉。

- `role`：用途分類，**必填**，從下方規格表該分類的 `role` 選一個，照實際用途選（加油機選 `tanker`，不要因為機體是運輸機就選 `transport`）。同類比較只跟同用途的比。
- `generation`：戰鬥機必填，寫成 `{"value":3,"src":"s1","note":"…"}`；要有來源寫明第幾代，說法不一就寫在 `note`。噴射以前的戰鬥機用 `prop-fighter`，不填世代。
- `maker`：寫公司正式名稱，多家用「、」分開，改名寫成「舊名（今 新名）」。網站會用它做廠商頁。
- `status`：全部處理完填 `verified`，還有沒查的填 `draft`。`demo` 只給網站原本的展示資料用。
- `id`：小寫英數與連字號，發出後不改；改名把舊的加進 `aliases`。個別艦用 `hms-`、`uss-` 前綴。不可用 `settings sidebar customize upgrade downloads add`，也不可用 `vs-`、`sim-`、`comment-` 開頭。
- `kind` 跟著分類（表內有寫）。`icon`：`missile torp gun ciws vls radar sonar ew engine ship tank heli jet`。
- `kpi`：最重要的 3 格 `[標籤, 顯示值, 單位, 出處]`。
- `countries`：使用國 ISO 兩碼，研製國放第一個。
- `branches`：每個使用國是哪些單位在用，例如 `{"US":["navy","marines"],"IR":["irgc"]}`；「國家與單位」頁靠它分類。可用 `army navy air marines ad rocket irgc coast other`（`ad` 是獨立的防空軍、`rocket` 是火箭軍或戰略軍）。只寫來源看得出來的；整個不寫就依分類歸到最常見的軍種。
- `year`：服役年。只查到大約年代時不要硬填，改用 `"year_text":{"text":"1950 年代","src":"s1"}`。
- 沒有改型或實戰：陣列留空，另外填 `variants_note` 或 `combat_note` 說明。
- `equip`：搭載元件與彈藥，每一格都要處理，寫法見下節。
- 更新既有資料時，`revision` 要比原本新；原本出處是 `unverified` 的數字要重新查。

## 搭載元件與彈藥（`equip`）

頁面右側的「搭載元件與彈藥」就是這一欄。每個分類有固定的欄位（下方規格表的「搭載 `equip`」那一行），**每一格都要落在三種狀態之一**：

| 狀態 | 寫法 |
|---|---|
| 查到 | 陣列，一項一筆：`[{"id":"mk41","note":"90 管","src":"s1"},{"name":"AN/SPQ-9B 雷達","src":"s1"}]` |
| 來源寫明沒有，或這型本來就不裝 | `{"none":"沒有艦砲","src":"s1"}` |
| 查不到 | `{"value":null,"searched":["英文維基百科條目","NavWeaps"]}`，至少 2 個實際看過的地方 |

- 資料庫有的裝備寫 `id`，頁面會連過去；沒有的寫 `name`。每一項都要有 `src`。
- 關聯**寫一邊就好**：艦艇的 `sam` 列了 `sm2`，標準二型的頁面會自動出現那艘艦；反過來在飛彈的 `platform` 列了艦艇也一樣。兩邊都有來源時，寫在平台那邊。
- 名稱寫型號加上是什麼：`AN/SLQ-32 電子戰系統`，不要只寫 `SLQ-32`。數量、批次、型別差異寫 `note`。
- 只寫這一型真的裝過的。別的改型才有的要在 `note` 標明是哪一型。
- `src` 那一頁要真的寫到這個型號，填完回頭搜一次；在別頁看到的就掛那一頁。
- 舊寫法 `mounted_on`、`fired_by`、`loadout` 不再使用；檢查時會提醒改寫。

## 艦艇：逐艦名冊與單艦

艦級（有逐艦名冊的分類）一定要有 `ships`，**每個使用國的每一艘都要列**，包含建造中、取消、移交與沉沒的艦：

```json
"ships_asof": "2026-12",
"ships_note": "名冊的限制，例如哪一欄查不到（選填）",
"ships": [{
  "name": "JS Kongō", "zh": "金剛號", "pennant": "DDG-173", "country": "JP",
  "status": "active", "fleet": "水上艦隊 第 1 水上戰群", "fleet_src": "s3",
  "homeport": "佐世保", "commissioned": "1993-03-25", "src": "s1"
}]
```

- `status`：`active` 服役中、`trials` 海試、`building` 建造中、`ordered` 已訂購、`planned` 規劃中、`reserve` 封存、`decommissioned` 已除役、`sunk` 戰沉、`lost` 事故損失、`target` 靶艦擊沉、`scrapped` 已拆解、`transferred` 移交他國、`museum` 博物館、`cancelled` 取消。
- `country` 是建造或首先服役的國家；移交後的國家寫 `to`，新艦名與日期寫 `note`。
- `fleet` 寫來源載明的**現行**編制（第幾艦隊、戰隊、打擊群）。查不到就不寫這個欄位，不要用母港推測。編制的出處跟艦名不同時，另填 `fleet_src`。
- 其他選填欄位：`batch builder ordered laid_down launched decommissioned id`。日期寫 `YYYY`、`YYYY-MM` 或 `YYYY-MM-DD`。資料庫有單艦資料時，`id` 填它的 id。
- `kpi`、`count` 的艘數要跟名冊一致。

單一艘艦（例如 `hms-sheffield`）加上 `"single": true` 與 `"class": "艦級 id"`，不用自己的名冊，但要改填單艦履歷。該填哪些欄位用 `node lets-gooooo/tools/lets.mjs spec ship single` 查。

## 部隊編制：航空、陸軍、防空與飛彈

飛機、直升機、無人機、戰車與裝甲車、火砲、防空系統、彈道飛彈要有 `units`，列出哪些部隊在用：

```json
"units_asof": "2026-12",
"units_note": "名單的限制，例如只查到聯隊層級（選填）",
"units": [{
  "name": "VMGR-252", "zh": "陸戰隊第 252 空中加油運輸中隊", "country": "US",
  "branch": "美國海軍陸戰隊", "base": "北卡羅來納州 Cherry Point",
  "qty": 12, "status": "active", "period": "2003 起", "note": "", "src": "s1"
}]
```

- `status`：`active` 現役、`converting` 換裝中、`planned` 計畫中、`retired` 已汰除、`disbanded` 已裁撤。
- 只寫公開來源載明的部隊、駐地與數量。查不到的格子不寫，不要推測，也不收來路不明的現況情報。
- 完全查不到部隊時，`units` 留空，在 `units_note` 說明查過哪裡。

## 容易填錯的欄位

- `compat_weapons` 逐類列（空對空、對地、反艦、反輻射、莢艙），只列來源寫明已整合的。
- `hobs`（離軸鎖定）和 `helmet`（頭盔瞄具）分開填：飛彈能看大角度，不代表飛機有頭盔可以指。
- `takeoff_m`、`landing_m` 一定要寫重量與條件；別的改型的數字要在 `note` 標明是哪一型。
- `armor_ke_mm`、`armor_ce_mm` 是等效均質鋼甲的**估計值**，`note` 寫明部位、型號與誰估的；沒有可靠估計就填 `null`。
- `submerged_days` 是不用呼吸管能待多久；核潛艦受補給限制，寫在 `endurance_days`。
- `combat_system` 要寫軟體版本或世代；沒有整合式系統就寫明各武器獨立操作。
- 「無」也是一種答案，但要有來源；來源沒提到要填 `null` 與 `searched`。

## 規格表

<!-- SPEC:BEGIN 由 tools/lets.mjs build 依 weapon-spec.json 產生，不要手改 -->

### `ssm` 反艦飛彈（kind: `munition`）

`role` 選一個：`subsonic` 次音速反艦飛彈、`supersonic` 超音速反艦飛彈、`hypersonic` 極音速反艦飛彈、`light` 輕型反艦飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `speed_mach` 速度：數字，Mach
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `wingspan_m` 翼展：數字，m
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `fuze` 引信：文字（可由 `equip.fuze` 帶入）
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `flight_altitude_m` 飛行高度：數字，m。巡航高度；末段高度寫進 text
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.motor` 發動機：火箭馬達、渦輪噴射、加力器的型號
- `equip.booster` 助推器：發射時先推一把、用完會丟掉的那一段；沒有就寫「沒有」
- `equip.control` 噴嘴與控制：靠什麼轉彎：向量噴嘴、燃氣舵、側推，或尾舵、前翼、彈翼
- `equip.wing` 彈翼：主翼、摺疊翼、長脊翼、尾翼的形式與數量
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `sam` 防空飛彈（kind: `munition`）

`role` 選一個：`point` 近程防空飛彈（自衛）、`area` 區域防空飛彈、`bmd` 彈道飛彈防禦攔截彈、`manpads` 肩射防空飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `min_range_km` 最小射程：數字，km
- `ceiling_m` 升限：數字，m
- `speed_mach` 速度：數字，Mach
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `launcher_type` 發射架：文字（可由 `equip.launcher` 帶入）
- `fire_control_radar` 射控雷達：文字（可由 `equip.radar_fc`、`equip.fc` 帶入）
- `reaction_time_s` 反應時間：數字，秒
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `combat_system` 戰鬥系統：文字。名稱＋軟體版本或世代，例如「神盾 Baseline 9.C2」；沒有整合式系統就寫明各自獨立（可由 `equip.cms` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.motor` 發動機：火箭馬達、渦輪噴射、加力器的型號
- `equip.booster` 助推器：發射時先推一把、用完會丟掉的那一段；沒有就寫「沒有」
- `equip.control` 噴嘴與控制：靠什麼轉彎：向量噴嘴、燃氣舵、側推，或尾舵、前翼、彈翼
- `equip.wing` 彈翼：主翼、摺疊翼、長脊翼、尾翼的形式與數量
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入
- `equip.fc` 搭配的射控：導引或射控雷達、指揮儀、戰鬥系統

### `airdefense` 防空系統（整套）（kind: `platform`）

`role` 選一個：`shorad` 短程防空系統、`mrad` 中程防空系統、`lrad` 長程防空系統、`bmd` 反彈道飛彈系統

- `compat_missiles` 使用飛彈：文字。能發射的每一種飛彈（可由 `equip.missile` 帶入）
- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `min_range_km` 最小射程：數字，km
- `ceiling_m` 升限：數字，m
- `launcher_vehicle` 發射車或發射井：文字。型號、每車幾枚（可由 `equip.launcher`、`equip.chassis` 帶入）
- `missiles_per_launcher` 每車待射飛彈：數字，枚
- `battery_layout` 營連編成：文字。一套有幾輛發射車、雷達、指揮車
- `radar` 雷達：文字（可由 `equip.radar`、`equip.radar_air`、`equip.radar_sfc` 帶入）
- `fire_control_radar` 射控雷達：文字（可由 `equip.radar_fc`、`equip.fc` 帶入）
- `engage_count` 同時接戰目標：數字，個
- `tracks` 同時追蹤：文字
- `c2` 指揮管制與網路：文字。指管系統、能否接入上層防空網（可由 `equip.c2` 帶入）
- `integration` 系統整合：文字。雷達、射控、發射架、飛彈怎麼接在同一套；協同接戰（CEC）、軟體升級
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）
- `reaction_time_s` 反應時間：數字，秒
- `emplace_min` 進入與撤出陣地：數字，分鐘。進入與撤出的時間不同就寫進 text
- `mobility` 機動方式：文字。牽引、自走、空運、底盤型號
- `crew` 乘員：數字，人
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.missile` 使用飛彈：整套系統使用的飛彈，新舊型都列
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.radar_air` 對空與多功能雷達：對空搜索、相位陣列、預警雷達
- `equip.radar_fc` 射控雷達與光電：照射、追蹤雷達與光電射控
- `equip.sensor` 光電與瞄準裝置：光電球、紅外線、瞄準莢艙、觀瞄鏡、頭盔瞄具
- `equip.gun` 主砲與機砲：主砲、副砲、機砲
- `equip.c2` 指揮與管制：指揮車、交戰控制站
- `equip.chassis` 底盤或牽引車：載具底盤、牽引車、拖車
- `equip.support` 支援車輛：裝填車、電源車、天線桅車

還要附 `units` 部隊編制。

### `aam` 空對空飛彈（kind: `munition`）

`role` 選一個：`wvr` 短程空對空飛彈、`bvr` 中長程空對空飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `min_range_km` 最小射程：數字，km
- `speed_mach` 速度：數字，Mach
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `wingspan_m` 翼展：數字，m
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `fuze` 引信：文字（可由 `equip.fuze` 帶入）
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `off_boresight_deg` 離軸角：數字，度
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `helmet` 頭盔瞄具：文字。型號，例如 JHMCS；沒有就寫明（可由 `equip.sensor`、`equip.mission` 帶入）
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.motor` 發動機：火箭馬達、渦輪噴射、加力器的型號
- `equip.booster` 助推器：發射時先推一把、用完會丟掉的那一段；沒有就寫「沒有」
- `equip.control` 噴嘴與控制：靠什麼轉彎：向量噴嘴、燃氣舵、側推，或尾舵、前翼、彈翼
- `equip.wing` 彈翼：主翼、摺疊翼、長脊翼、尾翼的形式與數量
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入
- `equip.fc` 搭配的射控：導引或射控雷達、指揮儀、戰鬥系統

### `lam` 對地飛彈與巡弋飛彈（kind: `munition`）

`role` 選一個：`cruise` 巡弋飛彈、`agm` 空對地飛彈、`arm` 反輻射飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `speed_mach` 速度：數字，Mach
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `accuracy_cep_m` 圓周誤差 CEP：數字，m
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `flight_altitude_m` 飛行高度：數字，m。巡航高度；末段高度寫進 text
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.motor` 發動機：火箭馬達、渦輪噴射、加力器的型號
- `equip.booster` 助推器：發射時先推一把、用完會丟掉的那一段；沒有就寫「沒有」
- `equip.control` 噴嘴與控制：靠什麼轉彎：向量噴嘴、燃氣舵、側推，或尾舵、前翼、彈翼
- `equip.wing` 彈翼：主翼、摺疊翼、長脊翼、尾翼的形式與數量
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `ballistic` 彈道飛彈與火箭（kind: `munition`）

`role` 選一個：`rocket` 多管火箭、`srbm` 短程彈道飛彈、`mrbm` 中程彈道飛彈、`icbm` 洲際彈道飛彈、`slbm` 潛射彈道飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `speed_mach` 速度：數字，Mach
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `accuracy_cep_m` 圓周誤差 CEP：數字，m
- `apogee_km` 彈道頂點：數字，km
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `launcher_vehicle` 發射車或發射井：文字。型號、每車幾枚（可由 `equip.launcher`、`equip.chassis` 帶入）
- `basing` 部署方式：文字。公路機動、鐵路、發射井、潛射、空射
- `prep_time_min` 發射準備時間：數字，分鐘
- `warhead_count` 彈頭數量：數字，枚。最多可攜；分導式寫進 text
- `stages` 節數與燃料：文字。幾節、固態或液態
- `decoys` 突防手段：文字。誘餌、機動彈頭、電子干擾

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.motor` 發動機：火箭馬達、渦輪噴射、加力器的型號
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

還要附 `units` 部隊編制。

### `bomb` 炸彈與導引炸彈（kind: `munition`）

`role` 選一個：`guided` 導引炸彈、`glide` 滑翔炸彈、`unguided` 無導引炸彈、`penetrator` 鑽地彈、`cluster` 集束炸彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `fuze` 引信：文字（可由 `equip.fuze` 帶入）
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `accuracy_cep_m` 圓周誤差 CEP：數字，m
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入
- `equip.fc` 搭配的射控：導引或射控雷達、指揮儀、戰鬥系統

### `atgm` 反裝甲飛彈（kind: `munition`）

`role` 選一個：`infantry` 步兵反裝甲飛彈、`vehicle` 車載／直升機反裝甲飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `min_range_km` 最小射程：數字，km
- `speed_ms` 飛行速度：數字，m/s
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `penetration_mm` 穿深：數字，mm
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `crew` 乘員：數字，人
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.motor` 發動機：火箭馬達、渦輪噴射、加力器的型號
- `equip.booster` 助推器：發射時先推一把、用完會丟掉的那一段；沒有就寫「沒有」
- `equip.control` 噴嘴與控制：靠什麼轉彎：向量噴嘴、燃氣舵、側推，或尾舵、前翼、彈翼
- `equip.wing` 彈翼：主翼、摺疊翼、長脊翼、尾翼的形式與數量
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.sight` 瞄具與附件：瞄準鏡、腳架、附件
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `infantry` 步兵武器（kind: `munition`）

`role` 選一個：`rifle` 步槍、`sniper` 狙擊與精準步槍、`smg` 衝鋒槍與手槍、`mg` 機槍、`grenade` 榴彈發射器、`rocket` 火箭筒與無後座力砲（要多填，見下）

- `cartridge` 彈藥口徑：文字。例如 5.56×45 mm
- `action` 自動方式：文字。短行程活塞、直接導氣、槍機後座
- `feed` 供彈方式：文字。彈匣、彈鏈與容量
- `rate_of_fire` 射速：數字，發/分
- `muzzle_velocity_ms` 初速：數字，m/s
- `eff_range_m` 有效射程：數字，m。點目標與面目標不同就寫進 text
- `barrel_mm` 槍管長度：數字，mm
- `length_m` 長度：數字，m
- `weight_kg` 全重：數字，kg
- `crew` 乘員：數字，人
- `sights` 瞄具與附件：文字（可由 `equip.sight` 帶入）
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.ammo` 使用彈藥：主要彈種
- `equip.sight` 瞄具與附件：瞄準鏡、腳架、附件
- `equip.mount` 砲塔與改型：砲塔、砲架、授權型的型號
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

`rocket` 火箭筒與無後座力砲另外要填：

- `penetration_mm` 穿深：數字，mm
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）

### `mine` 地雷、水雷與工兵裝備（kind: `munition`）

`role` 選一個：`at` 反戰車地雷（要多填，見下）、`ap` 人員殺傷雷、`naval` 水雷（要多填，見下）、`breach` 破障裝備

- `weight_kg` 全重：數字，kg
- `dimensions` 尺寸：文字
- `explosive_kg` 裝藥量：數字，kg
- `trigger` 觸發方式：文字
- `lay_method` 佈設方式：文字
- `countermeasure` 反制與掃除方式：文字
- `treaty` 條約限制：文字。渥太華公約、集束彈藥公約
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

`at` 反戰車地雷另外要填：

- `penetration_mm` 穿深：數字，mm

`naval` 水雷另外要填：

- `depth_m` 最大深度：數字，m

### `asw` 魚雷與反潛武器（kind: `munition`）

`role` 選一個：`torpedo-light` 輕型魚雷、`torpedo-heavy` 重型魚雷、`rocket` 反潛火箭、`mortar` 反潛迫砲與深水炸彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `speed_kn` 速度：數字，節
- `depth_m` 最大深度：數字，m
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字（可由 `equip.warhead` 帶入）
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `launch_platforms` 發射平台：文字（可由 `equip.platform`、`equip.launcher` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.motor` 發動機：火箭馬達、渦輪噴射、加力器的型號
- `equip.warhead` 彈頭：彈頭型號、重量、類型
- `equip.fuze` 引信：近發、觸發、延遲
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入
- `equip.fc` 搭配的射控：導引或射控雷達、指揮儀、戰鬥系統

### `drone` 無人機與遊蕩彈藥（kind: `platform`）

`role` 選一個：`recon` 偵察無人機、`ucav` 攻擊無人機、`loitering` 遊蕩彈藥

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `endurance_h` 滯空時間：數字，小時
- `max_speed_kmh` 最大速度：數字，km/h
- `ceiling_m` 升限：數字，m
- `mtow_kg` 最大起飛重量：數字，kg
- `payload_kg` 酬載：數字，kg
- `length_m` 長度：數字，m
- `wingspan_m` 翼展：數字，m
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `sensors` 感測器：文字（可由 `equip.radar_air`、`equip.radar_sfc`、`equip.radar_fc`、`equip.radar`、`equip.sensor`、`equip.sonar` 帶入）
- `launch_method` 發射與回收：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `engine_maker` 發動機廠牌：文字。公司正式名稱＋型號
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）
- `autonomy` 自主與操控：文字。衛星或視距鏈路、自主程度、地面站
- `compat_weapons` 相容武器：文字。逐類列出能掛的飛彈、炸彈、莢艙（可由 `equip.aam`、`equip.strike`、`equip.atgm`、`equip.bomb`、`equip.torpedo`、`equip.asw`、`equip.payload` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.sensor` 光電與瞄準裝置：光電球、紅外線、瞄準莢艙、觀瞄鏡、頭盔瞄具
- `equip.radar` 雷達：本身裝的雷達；步兵與牽引裝備沒有就寫「沒有」
- `equip.seeker` 導引與尋標器：尋標器或導引裝置的型號、體制
- `equip.payload` 武器與酬載：掛載武器、彈頭、偵察酬載
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.comms` 資料鏈與通信：資料鏈、無線電、控制站、戰場管理

不用填的：`recon` 免 導引與尋標器；`loitering` 免 雷達。

還要附 `units` 部隊編制。

### `gun` 艦砲、戰車砲與機砲（kind: `system`）

`role` 選一個：`naval-large` 大口徑艦砲（100 mm 以上）、`naval-medium` 中口徑艦砲（57–76 mm）、`naval-small` 小口徑艦砲、`aircraft` 機砲、`aa` 高射砲、`tank` 戰車砲、`vehicle` 車載機砲

- `caliber_mm` 口徑：數字，mm
- `barrel_calibers` 倍徑：數字，倍
- `range_gun` 最大射程：數字，km。註明彈種與仰角
- `rate_of_fire` 射速：數字，發/分
- `muzzle_velocity_ms` 初速：數字，m/s
- `shell_kg` 彈重：數字，kg
- `elevation_deg` 仰角：文字
- `ready_rounds` 待發彈藥：數字，發
- `weight_t` 重量：數字，t
- `crew` 乘員：數字，人
- `fire_control` 射控：文字（可由 `equip.radar_fc`、`equip.fc` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.ammo` 使用彈藥：主要彈種
- `equip.fc` 搭配的射控：導引或射控雷達、指揮儀、戰鬥系統
- `equip.mount` 砲塔與改型：砲塔、砲架、授權型的型號
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

不用填的：`tank` 免 搭配的射控、仰角、待發彈藥、乘員、射控；`vehicle` 免 搭配的射控、仰角、待發彈藥、乘員、射控。

### `artillery` 陸上火砲（kind: `platform`）

`role` 選一個：`towed` 牽引砲、`spg` 自走砲（要多填，見下）、`mlrs` 多管火箭砲車（要多填，見下）、`mortar` 迫擊砲

- `caliber_mm` 口徑：數字，mm
- `barrel_calibers` 倍徑：數字，倍
- `base_range_km` 標準彈射程：數字，km
- `ext_range` 增程彈與射程：文字。底排、火箭增程、導引砲彈各自射程
- `rate_of_fire` 射速：數字，發/分
- `muzzle_velocity_ms` 初速：數字，m/s
- `ammo_type` 彈種：文字（可由 `equip.ammo` 帶入）
- `elevation_deg` 仰角：文字
- `loader` 裝填方式：文字。人工或自動裝彈機、每分鐘幾發
- `ready_rounds` 待發彈藥：數字，發
- `emplace_min` 進入與撤出陣地：數字，分鐘。進入與撤出的時間不同就寫進 text
- `fire_control` 射控：文字（可由 `equip.radar_fc`、`equip.fc` 帶入）
- `mobility` 機動方式：文字。牽引、自走、空運、底盤型號
- `weight_t` 重量：數字，t
- `length_m` 長度：數字，m
- `crew` 乘員：數字，人
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.ammo` 使用彈藥：主要彈種
- `equip.sensor` 光電與瞄準裝置：光電球、紅外線、瞄準莢艙、觀瞄鏡、頭盔瞄具
- `equip.mg` 副武裝：同軸、車頂、艙門機槍與榴彈發射器
- `equip.chassis` 底盤或牽引車：載具底盤、牽引車、拖車
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.comms` 資料鏈與通信：資料鏈、無線電、控制站、戰場管理

不用填的：`towed` 免 動力、副武裝、資料鏈與通信；`mortar` 免 動力、副武裝、資料鏈與通信。

`spg` 自走砲另外要填：

- `max_speed_kmh` 最大速度：數字，km/h
- `road_range_km` 公路行程：數字，km
- `power_hp` 引擎馬力：數字，hp
- `armor` 裝甲：文字

`mlrs` 多管火箭砲車另外要填：

- `max_speed_kmh` 最大速度：數字，km/h
- `road_range_km` 公路行程：數字，km
- `compat_missiles` 使用飛彈：文字。能發射的每一種飛彈（可由 `equip.missile` 帶入）

還要附 `units` 部隊編制。

### `ciws` 近迫武器（kind: `system`）

`role` 選一個：`gun` 近迫砲、`missile` 近迫飛彈、`laser` 雷射近迫武器

- `caliber_mm` 口徑：數字，mm
- `range_gun` 最大射程：數字，km。註明彈種與仰角
- `rate_of_fire` 射速：數字，發/分
- `muzzle_velocity_ms` 初速：數字，m/s
- `ready_rounds` 待發彈藥：數字，發
- `weight_kg` 全重：數字，kg
- `guidance` 導引：文字。分中段與末段寫（可由 `equip.seeker` 帶入）
- `reaction_time_s` 反應時間：數字，秒
- `ammo_type` 彈種：文字（可由 `equip.ammo` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.gun` 主砲與機砲：主砲、副砲、機砲
- `equip.radar` 雷達：本身裝的雷達；步兵與牽引裝備沒有就寫「沒有」
- `equip.sensor` 光電與瞄準裝置：光電球、紅外線、瞄準莢艙、觀瞄鏡、頭盔瞄具
- `equip.ammo` 使用彈藥：主要彈種
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `radar` 雷達（kind: `system`）

`role` 選一個：`multifunction` 相位陣列多功能雷達、`search` 艦載搜索雷達、`fire-control` 射控雷達、`airborne` 機載雷達、`ground` 地面雷達

- `band` 頻段：文字
- `detect_range_km` 偵測距離：數字，km。註明目標種類與高度
- `array_width_m` 陣面寬度：數字，m
- `peak_power` 峰值功率：文字
- `coverage` 涵蓋範圍：文字
- `tracks` 同時追蹤：文字
- `weight_t` 重量：數字，t
- `radar_type` 雷達體制：文字
- `role` 用途：文字

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.partner` 搭配系統：一起運作的雷達、戰鬥系統、飛彈或聲納
- `equip.missile` 使用飛彈：整套系統使用的飛彈，新舊型都列
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `sonar` 聲納（kind: `system`）

`role` 選一個：`hull` 艦體聲納、`towed` 拖曳陣列聲納、`dipping` 吊放與可變深度聲納、`suite` 潛艦聲納系統、`mine` 獵雷聲納、`buoy` 聲納浮標、`network` 海底監聽網

- `band` 頻段：文字
- `detect_range_km` 偵測距離：數字，km。註明目標種類與高度
- `mode` 工作方式：文字
- `coverage` 涵蓋範圍：文字
- `weight_t` 重量：數字，t
- `role` 用途：文字

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.partner` 搭配系統：一起運作的雷達、戰鬥系統、飛彈或聲納
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `ew` 電子作戰與誘餌（kind: `system`）

`role` 選一個：`suite` 電子支援與干擾系統、`esm` 電子支援（偵收）、`jammer` 干擾機、`decoy` 誘餌與干擾絲

- `band` 頻段：文字
- `mode` 工作方式：文字
- `coverage` 涵蓋範圍：文字
- `weight_kg` 全重：數字，kg
- `ready_rounds` 待發彈藥：數字，發
- `role` 用途：文字

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.partner` 搭配系統：一起運作的雷達、戰鬥系統、飛彈或聲納
- `equip.munition` 可發射彈藥：能裝填的彈種
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `cms` 戰鬥系統（kind: `system`）

`role` 選一個：`naval` 艦載戰鬥系統、`ground` 陸基防空指管系統、`vehicle` 車載戰場管理系統、`air` 空中任務系統

- `functions` 主要功能：文字
- `architecture` 系統架構：文字。運算架構、顯控台、開放架構
- `baselines` 軟體版本：文字。每一代多了什麼
- `integrated_sensors` 整合的感測器：文字
- `integrated_weapons` 整合的武器：文字
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）
- `tracks` 同時追蹤：文字
- `engage_count` 同時接戰目標：數字，個
- `reaction_time_s` 反應時間：數字，秒
- `users` 搭載平台：文字（可由 `equip.platform` 帶入）
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.radar` 雷達：本身裝的雷達；步兵與牽引裝備沒有就寫「沒有」
- `equip.partner` 搭配系統：一起運作的雷達、戰鬥系統、飛彈或聲納
- `equip.missile` 使用飛彈：整套系統使用的飛彈，新舊型都列
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `optic` 光電與瞄準系統（kind: `system`）

`role` 選一個：`pod` 瞄準莢艙、`irst` 機上光電與紅外線搜索、`turret` 直升機觀瞄系統、`helmet` 頭盔瞄準具、`recon` 偵察莢艙、`mad` 磁異探測器

- `mode` 工作方式：文字
- `band` 頻段：文字
- `role` 用途：文字
- `detect_range_km` 偵測距離：數字，km。註明目標種類與高度
- `weight_kg` 全重：數字，kg
- `dimensions` 尺寸：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `users` 搭載平台：文字（可由 `equip.platform` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.partner` 搭配系統：一起運作的雷達、戰鬥系統、飛彈或聲納
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `protect` 裝甲與主動防護（kind: `system`）

`role` 選一個：`hard` 硬殺式主動防禦（要多填，見下）、`soft` 軟殺式主動防禦（要多填，見下）、`era` 反應裝甲（要多填，見下）、`passive` 複合裝甲與附加裝甲（要多填，見下）

- `mode` 工作方式：文字
- `role` 用途：文字
- `weight_kg` 全重：數字，kg
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `users` 搭載平台：文字（可由 `equip.platform` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.partner` 搭配系統：一起運作的雷達、戰鬥系統、飛彈或聲納
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

`hard` 硬殺式主動防禦另外要填：

- `coverage` 涵蓋範圍：文字
- `reaction_time_s` 反應時間：數字，秒
- `ready_rounds` 待發彈藥：數字，發

`soft` 軟殺式主動防禦另外要填：

- `coverage` 涵蓋範圍：文字
- `reaction_time_s` 反應時間：數字，秒
- `ready_rounds` 待發彈藥：數字，發

`era` 反應裝甲另外要填：

- `dimensions` 尺寸：文字

`passive` 複合裝甲與附加裝甲另外要填：

- `dimensions` 尺寸：文字

### `launcher` 發射器（kind: `system`）

`role` 選一個：`vls` 垂直發射系統、`canister` 固定式發射箱、`rail` 旋臂發射架

- `cells` 管數：數字，管
- `munitions` 可發射彈藥：文字（可由 `equip.munition` 帶入）
- `dimensions` 尺寸：文字
- `weight_t` 重量：數字，t
- `rate_of_fire_launch` 發射速率：文字
- `role` 用途：文字
- `integration` 系統整合：文字。雷達、射控、發射架、飛彈怎麼接在同一套；協同接戰（CEC）、軟體升級
- `users` 搭載平台：文字（可由 `equip.platform` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.munition` 可發射彈藥：能裝填的彈種
- `equip.fc` 搭配的射控：導引或射控雷達、指揮儀、戰鬥系統
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `tube` 魚雷發射管（kind: `system`）

`role` 選一個：`light` 輕型魚雷發射管、`heavy` 重型魚雷發射管

- `diameter_cm` 彈徑：數字，cm
- `cells` 管數：數字，管
- `munitions` 可發射彈藥：文字（可由 `equip.munition` 帶入）
- `dimensions` 尺寸：文字
- `weight_kg` 全重：數字，kg

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.munition` 可發射彈藥：能裝填的彈種
- `equip.fc` 搭配的射控：導引或射控雷達、指揮儀、戰鬥系統
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

### `engine` 動力系統（kind: `system`）

`role` 選一個：`gas-turbine` 艦用燃氣渦輪、`diesel` 柴油機、`petrol` 車用汽油引擎、`nuclear` 核反應爐（要多填，見下）、`jet` 噴射發動機（要多填，見下）、`turboprop` 渦輪螺旋槳發動機、`turboshaft` 渦輪軸發動機、`ramjet` 衝壓發動機（要多填，見下）、`piston` 航空活塞發動機、`propulsor` 船用推進器

- `power_shp` 軸馬力：數字，shp
- `weight_t` 重量：數字，t
- `dimensions` 尺寸：文字
- `efficiency` 熱效率：文字
- `fuel` 燃料：文字
- `engine_type` 引擎種類：文字
- `users` 搭載平台：文字（可由 `equip.platform` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.partner` 搭配系統：一起運作的雷達、戰鬥系統、飛彈或聲納
- `equip.platform` 發射或搭載平台：由哪些艦艇、飛機、車輛、部隊使用；資料庫裡的平台會自動列入

不用填的：`nuclear` 免 熱效率；`jet` 免 軸馬力；`ramjet` 免 軸馬力；`propulsor` 免 熱效率、燃料。

`nuclear` 核反應爐另外要填：

- `thermal_mw` 熱功率：數字，MW

`jet` 噴射發動機另外要填：

- `thrust_kn` 推力：數字，kN。最大（開後燃）；軍用推力寫進 text
- `afterburner` 後燃器：文字。有無；開後燃與不開的推力
- `bypass` 旁通比：文字
- `twr` 推重比：數字。註明重量條件

`ramjet` 衝壓發動機另外要填：

- `thrust_kn` 推力：數字，kN。最大（開後燃）；軍用推力寫進 text
- `speed_mach` 速度：數字，Mach

### `ship` 水面艦（kind: `platform`）

`role` 選一個：`cruiser` 巡洋艦、`destroyer` 驅逐艦、`frigate` 巡防艦、`corvette` 巡邏艦與護衛艇、`fast-attack` 飛彈快艇、`battleship` 戰艦、`amphibious` 兩棲艦、`auxiliary` 輔助艦、`mine` 獵雷與掃雷艦、`minelayer` 佈雷艦、`replenishment` 補給艦、`rescue` 救難艦、`intelligence` 電子偵察艦、`coastguard` 海巡艦

- `displacement_std_t` 標準排水量：數字，t
- `displacement_full_t` 滿載排水量：數字，t
- `length_ship_m` 艦長：數字，m
- `beam_m` 艦寬：數字，m
- `draft_m` 吃水：數字，m
- `speed_ship_kn` 航速：數字，節
- `range_nm` 續航距離：數字，浬。note 註明以幾節航行
- `endurance_days` 自持力：數字，天
- `crew` 乘員：數字，人
- `vls_cells` VLS：數字，管。沒有就填 0
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `power_shp` 軸馬力：數字，shp
- `radar` 雷達：文字（可由 `equip.radar`、`equip.radar_air`、`equip.radar_sfc` 帶入）
- `fire_control` 射控：文字（可由 `equip.radar_fc`、`equip.fc` 帶入）
- `sonar_suite` 聲納：文字（可由 `equip.sonar` 帶入）
- `ew_suite` 電子戰系統：文字（可由 `equip.ew` 帶入）
- `armament` 武裝：文字（可由 `equip.gun`、`equip.ciws`、`equip.sam`、`equip.strike`、`equip.asw` 帶入）
- `aviation` 艦載機設施：文字（可由 `equip.aircraft` 帶入）
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `combat_system` 戰鬥系統：文字。名稱＋軟體版本或世代，例如「神盾 Baseline 9.C2」；沒有整合式系統就寫明各自獨立（可由 `equip.cms` 帶入）
- `launchers` 發射系統：文字。每一種發射架的型號、數量、能裝什麼（可由 `equip.launcher` 帶入）
- `integration` 系統整合：文字。雷達、射控、發射架、飛彈怎麼接在同一套；協同接戰（CEC）、軟體升級
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.cms` 戰鬥系統：指揮管制與戰鬥系統的型號
- `equip.radar_air` 對空與多功能雷達：對空搜索、相位陣列、預警雷達
- `equip.radar_sfc` 對海與導航雷達：對海搜索、導航、低空搜索雷達
- `equip.radar_fc` 射控雷達與光電：照射、追蹤雷達與光電射控
- `equip.sonar` 聲納：艦體、拖曳、吊放、側面陣列
- `equip.ew` 電子戰與預警：電子偵收、干擾機、雷達警告
- `equip.decoy` 誘餌與反制：干擾絲、熱焰彈、魚雷誘餌、煙幕
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.sam` 防空飛彈：能發射的防空飛彈
- `equip.strike` 反艦與對地飛彈：反艦、巡弋、彈道、空對地、反輻射飛彈
- `equip.gun` 主砲與機砲：主砲、副砲、機砲
- `equip.ciws` 近迫與小口徑武器：近迫武器、機砲、機槍
- `equip.asw` 反潛武器與發射管：魚雷、反潛火箭、深水炸彈與發射管
- `equip.aircraft` 艦載機：常態或最多搭載的機型與數量
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.propulsor` 推進器：螺旋槳、噴水推進、泵噴、吊艙推進器的種類與數量

不用填的：`corvette` 免 戰鬥系統；`fast-attack` 免 戰鬥系統、艦載機；`amphibious` 免 戰鬥系統、反潛武器與發射管；`mine` 免 戰鬥系統、艦載機、反艦與對地飛彈；`minelayer` 免 戰鬥系統、戰鬥系統；`replenishment` 免 戰鬥系統、反艦與對地飛彈、反潛武器與發射管、聲納、戰鬥系統、聲納、VLS、系統整合；`rescue` 免 戰鬥系統、反艦與對地飛彈、防空飛彈、反潛武器與發射管、發射系統、戰鬥系統、發射系統、VLS、系統整合；`intelligence` 免 戰鬥系統、反艦與對地飛彈、反潛武器與發射管、發射系統、戰鬥系統、發射系統、VLS、系統整合；`coastguard` 免 戰鬥系統、戰鬥系統、VLS、系統整合。

艦級還要附 `ships` 逐艦名冊。

### `carrier` 航空母艦（kind: `platform`）

`role` 選一個：`catobar` 彈射起降航艦、`stobar` 滑躍起飛攔阻降落航艦、`stovl` 短場起飛垂直降落航艦、`helicopter` 直升機航艦

- `displacement_std_t` 標準排水量：數字，t
- `displacement_full_t` 滿載排水量：數字，t
- `length_ship_m` 艦長：數字，m
- `beam_m` 艦寬：數字，m
- `draft_m` 吃水：數字，m
- `speed_ship_kn` 航速：數字，節
- `range_nm` 續航距離：數字，浬。note 註明以幾節航行
- `endurance_days` 自持力：數字，天
- `crew` 乘員：數字，人
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `power_shp` 軸馬力：數字，shp
- `radar` 雷達：文字（可由 `equip.radar`、`equip.radar_air`、`equip.radar_sfc` 帶入）
- `fire_control` 射控：文字（可由 `equip.radar_fc`、`equip.fc` 帶入）
- `sonar_suite` 聲納：文字（可由 `equip.sonar` 帶入）
- `ew_suite` 電子戰系統：文字（可由 `equip.ew` 帶入）
- `armament` 武裝：文字（可由 `equip.gun`、`equip.ciws`、`equip.sam`、`equip.strike`、`equip.asw` 帶入）
- `air_wing` 艦載機：文字（可由 `equip.aircraft` 帶入）
- `deck` 飛行甲板：文字
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `catapult` 彈射系統：文字。蒸汽、電磁或無；型號與數量；滑躍甲板寫角度
- `arresting` 攔阻系統：文字。型號與攔阻索數量；垂直降落不需要就寫明
- `elevators` 升降機：文字。飛機與彈藥升降機數量
- `sortie_rate` 出擊架次：文字。每日持續與最高架次，註明是設計值還是實測
- `combat_system` 戰鬥系統：文字。名稱＋軟體版本或世代，例如「神盾 Baseline 9.C2」；沒有整合式系統就寫明各自獨立（可由 `equip.cms` 帶入）
- `launchers` 發射系統：文字。每一種發射架的型號、數量、能裝什麼（可由 `equip.launcher` 帶入）
- `integration` 系統整合：文字。雷達、射控、發射架、飛彈怎麼接在同一套；協同接戰（CEC）、軟體升級
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.cms` 戰鬥系統：指揮管制與戰鬥系統的型號
- `equip.radar_air` 對空與多功能雷達：對空搜索、相位陣列、預警雷達
- `equip.radar_sfc` 對海與導航雷達：對海搜索、導航、低空搜索雷達
- `equip.radar_fc` 射控雷達與光電：照射、追蹤雷達與光電射控
- `equip.sonar` 聲納：艦體、拖曳、吊放、側面陣列
- `equip.ew` 電子戰與預警：電子偵收、干擾機、雷達警告
- `equip.decoy` 誘餌與反制：干擾絲、熱焰彈、魚雷誘餌、煙幕
- `equip.launcher` 發射系統：垂直發射、旋臂、發射箱、發射架、掛架
- `equip.sam` 防空飛彈：能發射的防空飛彈
- `equip.strike` 反艦與對地飛彈：反艦、巡弋、彈道、空對地、反輻射飛彈
- `equip.gun` 主砲與機砲：主砲、副砲、機砲
- `equip.ciws` 近迫與小口徑武器：近迫武器、機砲、機槍
- `equip.asw` 反潛武器與發射管：魚雷、反潛火箭、深水炸彈與發射管
- `equip.aircraft` 艦載機：常態或最多搭載的機型與數量
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.propulsor` 推進器：螺旋槳、噴水推進、泵噴、吊艙推進器的種類與數量

艦級還要附 `ships` 逐艦名冊。

### `sub` 潛艦（kind: `platform`）

`role` 選一個：`ssn` 核動力攻擊潛艦、`ssbn` 彈道飛彈潛艦（要多填，見下）、`ssgn` 巡弋飛彈潛艦（要多填，見下）、`ssk` 柴電潛艦（要多填，見下）、`ssp` AIP 潛艦（要多填，見下）

- `displacement_surf_t` 水面排水量：數字，t
- `displacement_sub_t` 水下排水量：數字，t
- `length_ship_m` 艦長：數字，m
- `beam_m` 艦寬：數字，m
- `speed_ship_kn` 航速：數字，節
- `speed_sub_kn` 水下航速：數字，節
- `depth_m` 最大深度：數字，m
- `range_nm` 續航距離：數字，浬。note 註明以幾節航行
- `submerged_range_nm` 水下航程：數字，浬。註明航速
- `submerged_days` 水下連續任務：數字，天。不用呼吸管能待多久；範圍寫進 text
- `endurance_days` 自持力：數字，天
- `crew` 乘員：數字，人
- `drive_type` 推進型式：文字。核動力、柴電、柴電＋AIP
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `how_it_works` 運作原理：文字。從充電、潛航到長時間潛伏，用 2–3 句說清楚
- `quieting` 靜音措施：文字。螺旋槳、浮筏、消音瓦、船體去磁
- `combat_system` 戰鬥系統：文字。名稱＋軟體版本或世代，例如「神盾 Baseline 9.C2」；沒有整合式系統就寫明各自獨立（可由 `equip.cms` 帶入）
- `integration` 系統整合：文字。雷達、射控、發射架、飛彈怎麼接在同一套；協同接戰（CEC）、軟體升級
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）
- `sensors` 感測器：文字（可由 `equip.radar_air`、`equip.radar_sfc`、`equip.radar_fc`、`equip.radar`、`equip.sensor`、`equip.sonar` 帶入）
- `sonar_suite` 聲納：文字（可由 `equip.sonar` 帶入）
- `ew_suite` 電子戰系統：文字（可由 `equip.ew` 帶入）
- `tubes` 魚雷管：文字（可由 `equip.asw`、`equip.tube`、`equip.torpedo` 帶入）
- `armament` 武裝：文字（可由 `equip.gun`、`equip.ciws`、`equip.sam`、`equip.strike`、`equip.asw` 帶入）
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.cms` 戰鬥系統：指揮管制與戰鬥系統的型號
- `equip.radar_sfc` 對海與導航雷達：對海搜索、導航、低空搜索雷達
- `equip.sonar` 聲納：艦體、拖曳、吊放、側面陣列
- `equip.ew` 電子戰與預警：電子偵收、干擾機、雷達警告
- `equip.decoy` 誘餌與反制：干擾絲、熱焰彈、魚雷誘餌、煙幕
- `equip.tube` 魚雷發射管：管數與口徑
- `equip.torpedo` 魚雷與水雷：能發射的魚雷與水雷
- `equip.strike` 反艦與對地飛彈：反艦、巡弋、彈道、空對地、反輻射飛彈
- `equip.gun` 主砲與機砲：主砲、副砲、機砲
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.propulsor` 推進器：螺旋槳、噴水推進、泵噴、吊艙推進器的種類與數量

`ssbn` 彈道飛彈潛艦另外要填：

- `launchers` 發射系統：文字。每一種發射架的型號、數量、能裝什麼（可由 `equip.launcher` 帶入）

`ssgn` 巡弋飛彈潛艦另外要填：

- `launchers` 發射系統：文字。每一種發射架的型號、數量、能裝什麼（可由 `equip.launcher` 帶入）

`ssk` 柴電潛艦另外要填：

- `battery` 電池：文字。鉛酸或鋰離子、組數
- `recharge` 充電方式：文字。呼吸管、水面、AIP 慢充；柴油發電機型號與數量

`ssp` AIP 潛艦另外要填：

- `aip` AIP 系統：文字。燃料電池、史特靈、MESMA 或無；型號與功率
- `battery` 電池：文字。鉛酸或鋰離子、組數
- `recharge` 充電方式：文字。呼吸管、水面、AIP 慢充；柴油發電機型號與數量

艦級還要附 `ships` 逐艦名冊。

### `aircraft` 定翼機（kind: `platform`）

`role` 選一個：`fighter` 戰鬥機（另填 `generation`：1、2、3、4、4.5、5、6）（要多填，見下）、`prop-fighter` 螺旋槳戰鬥機（要多填，見下）、`attack` 攻擊機（要多填，見下）、`bomber` 轟炸機（要多填，見下）、`tanker` 空中加油機（要多填，見下）、`patrol` 海上巡邏／反潛機（要多填，見下）、`aew` 空中預警機（要多填，見下）、`ew` 電子作戰機（要多填，見下）、`recon` 偵察機（要多填，見下）、`transport` 運輸機（要多填，見下）、`bizjet` 商務噴射機（軍用改裝）（要多填，見下）、`trainer` 教練機（要多填，見下）

- `first_flight` 首飛：文字
- `retired` 除役：文字
- `max_speed_kmh` 最大速度：數字，km/h
- `combat_radius_km` 作戰半徑：數字，km。note 一定要寫掛載與剖面
- `ferry_range_km` 航程：數字，km
- `ceiling_m` 升限：數字，m
- `climb_ms` 爬升率：數字，m/s
- `empty_kg` 空重：數字，kg
- `mtow_kg` 最大起飛重量：數字，kg
- `payload_kg` 酬載：數字，kg
- `hardpoints` 掛點：文字
- `length_air_m` 機長：數字，m
- `wingspan_m` 翼展：數字，m
- `height_m` 高度：數字，m
- `crew` 乘員：數字，人
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `thrust` 推力：文字
- `radar` 雷達：文字（可由 `equip.radar`、`equip.radar_air`、`equip.radar_sfc` 帶入）
- `armament` 武裝：文字（可由 `equip.gun`、`equip.ciws`、`equip.sam`、`equip.strike`、`equip.asw` 帶入）
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `engine_maker` 發動機廠牌：文字。公司正式名稱＋型號
- `seats` 座艙配置：文字。單座、雙座；哪個改型是雙座
- `avionics` 任務與航電系統：文字。任務電腦、光電莢艙、軟體版本（可由 `equip.mission`、`equip.sensor`、`equip.comms` 帶入）
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）
- `ew_suite` 電子戰系統：文字（可由 `equip.ew` 帶入）
- `compat_weapons` 相容武器：文字。逐類列出能掛的飛彈、炸彈、莢艙（可由 `equip.aam`、`equip.strike`、`equip.atgm`、`equip.bomb`、`equip.torpedo`、`equip.asw`、`equip.payload` 帶入）
- `flares` 熱焰彈：文字。投放器型號與數量（可由 `equip.decoy` 帶入）
- `chaff` 箔條：文字。投放器型號與數量；其他誘餌也寫（可由 `equip.decoy` 帶入）
- `takeoff_m` 起飛所需距離：數字，m。註明重量與條件；短場數值寫進 text
- `landing_m` 落地所需距離：數字，m。註明重量與條件
- `stol` 短場起降能力：文字。短場、垂直、滑躍、彈射、簡易跑道
- `refuel` 空中加油：文字。能否受油、錐管或硬管；能否替別人加油

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.radar` 雷達：本身裝的雷達；步兵與牽引裝備沒有就寫「沒有」
- `equip.sensor` 光電與瞄準裝置：光電球、紅外線、瞄準莢艙、觀瞄鏡、頭盔瞄具
- `equip.mission` 任務裝備：聲標、磁異探測、相機、預警或干擾任務系統
- `equip.ew` 電子戰與預警：電子偵收、干擾機、雷達警告
- `equip.decoy` 誘餌與反制：干擾絲、熱焰彈、魚雷誘餌、煙幕
- `equip.gun` 主砲與機砲：主砲、副砲、機砲
- `equip.aam` 空對空飛彈：能掛的空對空飛彈
- `equip.strike` 反艦與對地飛彈：反艦、巡弋、彈道、空對地、反輻射飛彈
- `equip.bomb` 炸彈與火箭：炸彈、導引炸彈、火箭、核彈
- `equip.asw` 反潛武器與發射管：魚雷、反潛火箭、深水炸彈與發射管
- `equip.pod` 莢艙與副油箱：副油箱、空中加油莢艙、偵察莢艙
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.comms` 資料鏈與通信：資料鏈、無線電、控制站、戰場管理

不用填的：`fighter` 免 任務裝備、反潛武器與發射管；`prop-fighter` 免 任務裝備、反潛武器與發射管、反艦與對地飛彈；`attack` 免 任務裝備、反潛武器與發射管；`bomber` 免 任務裝備、反潛武器與發射管；`tanker` 免 光電與瞄準裝置、空對空飛彈、反艦與對地飛彈、炸彈與火箭、反潛武器與發射管、主砲與機砲；`patrol` 免 空對空飛彈；`aew` 免 光電與瞄準裝置、主砲與機砲、空對空飛彈、反艦與對地飛彈、炸彈與火箭、反潛武器與發射管、莢艙與副油箱；`ew` 免 反潛武器與發射管、主砲與機砲、炸彈與火箭；`recon` 免 主砲與機砲、空對空飛彈、反艦與對地飛彈、炸彈與火箭、反潛武器與發射管；`transport` 免 任務裝備、主砲與機砲、空對空飛彈、反艦與對地飛彈、炸彈與火箭、反潛武器與發射管、莢艙與副油箱；`bizjet` 免 主砲與機砲、空對空飛彈、反艦與對地飛彈、炸彈與火箭、反潛武器與發射管、莢艙與副油箱；`trainer` 免 任務裝備、反潛武器與發射管、電子戰與預警。

`fighter` 戰鬥機另外要填：

- `afterburner` 後燃器：文字。有無；開後燃與不開的推力
- `intake` 進氣道設計：文字。位置、固定或可調、DSI、S 形
- `hobs` 離軸鎖定與發射：文字。能否大角度離軸發射、搭配哪種飛彈與角度
- `helmet` 頭盔瞄具：文字。型號，例如 JHMCS；沒有就寫明（可由 `equip.sensor`、`equip.mission` 帶入）
- `twr` 推重比：數字。註明重量條件
- `g_limit` 過載上限：數字，G
- `stealth` 匿蹤設計：文字。外形、塗料、內置彈艙；沒有就寫明

`prop-fighter` 螺旋槳戰鬥機另外要填：

- `g_limit` 過載上限：數字，G

`attack` 攻擊機另外要填：

- `afterburner` 後燃器：文字。有無；開後燃與不開的推力
- `intake` 進氣道設計：文字。位置、固定或可調、DSI、S 形
- `hobs` 離軸鎖定與發射：文字。能否大角度離軸發射、搭配哪種飛彈與角度
- `helmet` 頭盔瞄具：文字。型號，例如 JHMCS；沒有就寫明（可由 `equip.sensor`、`equip.mission` 帶入）
- `twr` 推重比：數字。註明重量條件
- `g_limit` 過載上限：數字，G
- `stealth` 匿蹤設計：文字。外形、塗料、內置彈艙；沒有就寫明

`bomber` 轟炸機另外要填：

- `bomb_bay` 彈艙：文字。內置掛載量與掛架
- `intake` 進氣道設計：文字。位置、固定或可調、DSI、S 形
- `stealth` 匿蹤設計：文字。外形、塗料、內置彈艙；沒有就寫明

`tanker` 空中加油機另外要填：

- `fuel_offload_kg` 可供油量：數字，kg
- `refuel_method` 加油方式：文字。硬管、軟管浮錨；同時可加幾架

`patrol` 海上巡邏／反潛機另外要填：

- `mission_sensors` 任務感測器：文字。搜潛、預警或偵察用的裝備（可由 `equip.mission`、`equip.sensor`、`equip.radar`、`equip.sonar` 帶入）
- `sonobuoys` 聲標：文字。攜帶數量與型號
- `endurance_h` 滯空時間：數字，小時

`aew` 空中預警機另外要填：

- `mission_sensors` 任務感測器：文字。搜潛、預警或偵察用的裝備（可由 `equip.mission`、`equip.sensor`、`equip.radar`、`equip.sonar` 帶入）
- `endurance_h` 滯空時間：數字，小時

`ew` 電子作戰機另外要填：

- `mission_sensors` 任務感測器：文字。搜潛、預警或偵察用的裝備（可由 `equip.mission`、`equip.sensor`、`equip.radar`、`equip.sonar` 帶入）
- `endurance_h` 滯空時間：數字，小時

`recon` 偵察機另外要填：

- `mission_sensors` 任務感測器：文字。搜潛、預警或偵察用的裝備（可由 `equip.mission`、`equip.sensor`、`equip.radar`、`equip.sonar` 帶入）
- `endurance_h` 滯空時間：數字，小時

`transport` 運輸機另外要填：

- `cabin` 貨艙與載運量：文字。尺寸、人數、棧板、傘兵

`bizjet` 商務噴射機（軍用改裝）另外要填：

- `cabin` 貨艙與載運量：文字。尺寸、人數、棧板、傘兵

`trainer` 教練機另外要填：

- `intake` 進氣道設計：文字。位置、固定或可調、DSI、S 形
- `helmet` 頭盔瞄具：文字。型號，例如 JHMCS；沒有就寫明（可由 `equip.sensor`、`equip.mission` 帶入）
- `g_limit` 過載上限：數字，G

還要附 `units` 部隊編制。

### `heli` 直升機（kind: `platform`）

`role` 選一個：`maritime` 海上／反潛直升機（要多填，見下）、`attack` 攻擊直升機（要多填，見下）、`utility` 通用直升機（要多填，見下）、`transport` 運輸直升機（要多填，見下）

- `first_flight` 首飛：文字
- `retired` 除役：文字
- `max_speed_kmh` 最大速度：數字，km/h
- `ferry_range_km` 航程：數字，km
- `endurance_h` 滯空時間：數字，小時
- `ceiling_m` 升限：數字，m
- `empty_kg` 空重：數字，kg
- `mtow_kg` 最大起飛重量：數字，kg
- `payload_kg` 酬載：數字，kg
- `length_air_m` 機長：數字，m
- `rotor_m` 主旋翼直徑：數字，m
- `height_m` 高度：數字，m
- `crew` 乘員：數字，人
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `radar` 雷達：文字（可由 `equip.radar`、`equip.radar_air`、`equip.radar_sfc` 帶入）
- `armament` 武裝：文字（可由 `equip.gun`、`equip.ciws`、`equip.sam`、`equip.strike`、`equip.asw` 帶入）
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑
- `engine_maker` 發動機廠牌：文字。公司正式名稱＋型號
- `avionics` 任務與航電系統：文字。任務電腦、光電莢艙、軟體版本（可由 `equip.mission`、`equip.sensor`、`equip.comms` 帶入）
- `datalink` 資料鏈：文字。Link 11／16／22、CEC、專用鏈路（可由 `equip.comms`、`equip.mission`、`equip.c2` 帶入）
- `ew_suite` 電子戰系統：文字（可由 `equip.ew` 帶入）
- `compat_weapons` 相容武器：文字。逐類列出能掛的飛彈、炸彈、莢艙（可由 `equip.aam`、`equip.strike`、`equip.atgm`、`equip.bomb`、`equip.torpedo`、`equip.asw`、`equip.payload` 帶入）
- `flares` 熱焰彈：文字。投放器型號與數量（可由 `equip.decoy` 帶入）
- `chaff` 箔條：文字。投放器型號與數量；其他誘餌也寫（可由 `equip.decoy` 帶入）
- `refuel` 空中加油：文字。能否受油、錐管或硬管；能否替別人加油

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.radar` 雷達：本身裝的雷達；步兵與牽引裝備沒有就寫「沒有」
- `equip.sensor` 光電與瞄準裝置：光電球、紅外線、瞄準莢艙、觀瞄鏡、頭盔瞄具
- `equip.sonar` 聲納：艦體、拖曳、吊放、側面陣列
- `equip.ew` 電子戰與預警：電子偵收、干擾機、雷達警告
- `equip.decoy` 誘餌與反制：干擾絲、熱焰彈、魚雷誘餌、煙幕
- `equip.mg` 副武裝：同軸、車頂、艙門機槍與榴彈發射器
- `equip.strike` 反艦與對地飛彈：反艦、巡弋、彈道、空對地、反輻射飛彈
- `equip.bomb` 炸彈與火箭：炸彈、導引炸彈、火箭、核彈
- `equip.asw` 反潛武器與發射管：魚雷、反潛火箭、深水炸彈與發射管
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.comms` 資料鏈與通信：資料鏈、無線電、控制站、戰場管理

不用填的：`attack` 免 聲納、反潛武器與發射管；`utility` 免 聲納、反潛武器與發射管、雷達；`transport` 免 聲納、反潛武器與發射管、雷達、反艦與對地飛彈、炸彈與火箭。

`maritime` 海上／反潛直升機另外要填：

- `mission_sensors` 任務感測器：文字。搜潛、預警或偵察用的裝備（可由 `equip.mission`、`equip.sensor`、`equip.radar`、`equip.sonar` 帶入）
- `sonobuoys` 聲標：文字。攜帶數量與型號
- `shipborne` 上艦能力：文字。折疊旋翼、甲板固定、著艦輔助

`attack` 攻擊直升機另外要填：

- `helmet` 頭盔瞄具：文字。型號，例如 JHMCS；沒有就寫明（可由 `equip.sensor`、`equip.mission` 帶入）
- `protection` 防護：文字。裝甲座椅、自封油箱、耐墜

`utility` 通用直升機另外要填：

- `cabin` 貨艙與載運量：文字。尺寸、人數、棧板、傘兵

`transport` 運輸直升機另外要填：

- `cabin` 貨艙與載運量：文字。尺寸、人數、棧板、傘兵

還要附 `units` 部隊編制。

### `vehicle` 裝甲車與戰車（kind: `platform`）

`role` 選一個：`mbt` 主力戰車（要多填，見下）、`light-tank` 輕戰車與機動砲車（要多填，見下）、`ifv` 步兵戰鬥車（要多填，見下）、`apc` 裝甲運兵車（要多填，見下）、`spaa` 自走防空車（要多填，見下）

- `weight_t` 重量：數字，t
- `length_m` 長度：數字，m
- `width_m` 寬度：數字，m
- `height_m` 高度：數字，m
- `crew` 乘員：數字，人
- `max_speed_kmh` 最大速度：數字，km/h
- `road_range_km` 公路行程：數字，km
- `power_hp` 引擎馬力：數字，hp
- `pwr` 功重比：數字，hp/t
- `propulsion` 動力：文字（可由 `equip.engine`、`equip.motor` 帶入）
- `engine_maker` 發動機廠牌：文字。公司正式名稱＋型號
- `main_gun` 主砲：文字（可由 `equip.gun` 帶入）
- `secondary_guns` 副武裝：文字（可由 `equip.mg`、`equip.ciws` 帶入）
- `ready_rounds` 待發彈藥：數字，發
- `fire_control` 射控：文字（可由 `equip.radar_fc`、`equip.fc` 帶入）
- `sensors` 感測器：文字（可由 `equip.radar_air`、`equip.radar_sfc`、`equip.radar_fc`、`equip.radar`、`equip.sensor`、`equip.sonar` 帶入）
- `stabilizer` 行進間射擊：文字。砲身穩定、獵殲能力
- `bms` 戰場管理系統：文字
- `armor` 裝甲：文字
- `era` 反應裝甲：文字。型號與世代、覆蓋部位；沒有就寫明（可由 `equip.aps` 帶入）
- `aps` 主動防禦系統（APS）：文字。硬殺：戰利品、鐵拳；軟殺：Shtora；標配或加裝（可由 `equip.aps` 帶入）
- `soft_kill` 煙幕與警告：文字。煙幕發射器、雷射警告（可由 `equip.aps` 帶入）
- `fording_m` 涉水深度：數字，m。不準備；加裝呼吸管的寫進 text
- `obstacle` 越障能力：文字。爬坡、越牆、越壕
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

搭載（每一格都要填，寫法見「搭載」一節）：

- `equip.gun` 主砲與機砲：主砲、副砲、機砲
- `equip.ammo` 使用彈藥：主要彈種
- `equip.mg` 副武裝：同軸、車頂、艙門機槍與榴彈發射器
- `equip.atgm` 飛彈：反裝甲或防空飛彈
- `equip.sensor` 光電與瞄準裝置：光電球、紅外線、瞄準莢艙、觀瞄鏡、頭盔瞄具
- `equip.radar` 雷達：本身裝的雷達；步兵與牽引裝備沒有就寫「沒有」
- `equip.aps` 主動防護與煙幕：主動防禦系統、煙幕發射器
- `equip.engine` 動力：主機、發動機、反應爐的型號與數量
- `equip.comms` 資料鏈與通信：資料鏈、無線電、控制站、戰場管理

不用填的：`mbt` 免 雷達；`light-tank` 免 雷達；`ifv` 免 雷達；`apc` 免 雷達、使用彈藥、飛彈；`spaa` 免 飛彈、主動防護與煙幕。

`mbt` 主力戰車另外要填：

- `caliber_mm_main` 主砲口徑：數字，mm
- `gun_type` 主砲型式：文字。型號、滑膛或線膛、倍徑
- `main_round` 主力彈種與穿深：文字。尾翼穩定脫殼穿甲彈、高爆彈；穿深註明距離（可由 `equip.ammo` 帶入）
- `loader` 裝填方式：文字。人工或自動裝彈機、每分鐘幾發
- `armor_ke_mm` 正面抗穿甲彈：數字，mm。等效均質鋼甲（RHAe）；一定是估計值，註明是誰估的與部位
- `armor_ce_mm` 正面抗化學能彈：數字，mm。等效均質鋼甲（RHAe）；估計值

`light-tank` 輕戰車與機動砲車另外要填：

- `caliber_mm_main` 主砲口徑：數字，mm
- `gun_type` 主砲型式：文字。型號、滑膛或線膛、倍徑
- `main_round` 主力彈種與穿深：文字。尾翼穩定脫殼穿甲彈、高爆彈；穿深註明距離（可由 `equip.ammo` 帶入）
- `loader` 裝填方式：文字。人工或自動裝彈機、每分鐘幾發

`ifv` 步兵戰鬥車另外要填：

- `caliber_mm_main` 主砲口徑：數字，mm
- `troops` 載運兵員：數字，人

`apc` 裝甲運兵車另外要填：

- `troops` 載運兵員：數字，人

`spaa` 自走防空車另外要填：

- `range_gun` 最大射程：數字，km。註明彈種與仰角
- `radar` 雷達：文字（可由 `equip.radar`、`equip.radar_air`、`equip.radar_sfc` 帶入）

還要附 `units` 部隊編制。

<!-- SPEC:END -->
