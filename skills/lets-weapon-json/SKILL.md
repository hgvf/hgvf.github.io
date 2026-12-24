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
2. 從最下方規格表選**一個** `category`，把它的欄位列成清單，逐項去查。
3. 至少看兩個獨立來源。數字不同時採官方，另一個寫進 `facts`，例如 `["射程的另一說法","130 km（SIPRI）","s2"]`。
4. 每項規格都要落在兩種狀態之一：
   - 查到：`{"value":70,"src":"s1"}`。範圍或條件寫在 `text`：`{"value":50,"text":"50–70","src":"s1"}`，`value` 取保守值。
   - 查不到：`{"value":null,"searched":["navy.mil fact file","NavWeaps"]}`，**至少 2 個實際查過的地方**。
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
  "facts": [["項目", "說明", "s1"]],
  "kpi": [["射程", "9", "km", "s1"]],
  "variants": [{"name": "Block 1", "year": 1999, "note": "差異", "src": "s1"}],
  "usage": [{"text": "通常怎麼用", "src": "s1"}],
  "combat": [{"date": "1982-05-04", "conflict": "福克蘭戰爭", "who": "發射方", "result": "結果", "src": "s2"}],
  "guidance": [{"phase": "末段", "method": "紅外線", "note": "", "src": "s1"}],
  "mounted_on": [{"id": "arleigh-burke", "note": "", "src": "s1"}],
  "fired_by": [],
  "suppliers": [["子系統", "廠商", "s1"]],
  "sources": {"s1": {"type": "官方", "title": "頁面標題", "url": "https://…"}}
}
```

（上面的數值只示範格式，不要照抄。）

- `role`：用途分類，**必填**，從下方規格表該分類的 `role` 選一個，照實際用途選（加油機選 `tanker`，不要因為機體是運輸機就選 `transport`）。同類比較只跟同用途的比。
- `generation`：戰鬥機必填，寫成 `{"value":3,"src":"s1","note":"…"}`；要有來源寫明第幾代，說法不一就寫在 `note`。噴射以前的戰鬥機用 `prop-fighter`，不填世代。
- `maker`：寫公司正式名稱，多家用「、」分開，改名寫成「舊名（今 新名）」。網站會用它做廠商頁。
- `status`：全部處理完填 `verified`，還有沒查的填 `draft`。`demo` 只給網站原本的展示資料用。
- `id`：小寫英數與連字號，發出後不改；改名把舊的加進 `aliases`。個別艦用 `hms-`、`uss-` 前綴。不可用 `settings sidebar customize upgrade downloads add`，也不可用 `vs-`、`sim-`、`comment-` 開頭。
- `kind` 跟著分類（表內有寫）。`icon`：`missile torp gun ciws vls radar sonar ew engine ship heli jet`。
- `kpi`：最重要的 3 格 `[標籤, 顯示值, 單位, 出處]`。
- `countries`：使用國 ISO 兩碼，研製國放第一個。
- 沒有改型或實戰：陣列留空，另外填 `variants_note` 或 `combat_note` 說明。
- 關聯要**雙向**：平台的 `loadout` 列了某飛彈，飛彈的 `mounted_on` 或 `fired_by` 也要列回去。對方也需要更新時，整包輸出 `{"weapons":[…]}`。
- `mounted_on`／`fired_by`／`loadout` 的 `id` 必須是資料庫裡有的，或同一包新增的。
- 更新既有資料時，`revision` 要比原本新；原本出處是 `unverified` 的數字要重新查。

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
- `warhead_type` 彈頭種類：文字
- `fuze` 引信：文字
- `guidance` 導引：文字。分中段與末段寫
- `propulsion` 動力：文字
- `flight_altitude_m` 飛行高度：數字，m。巡航高度；末段高度寫進 text
- `launch_platforms` 發射平台：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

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
- `warhead_type` 彈頭種類：文字
- `guidance` 導引：文字。分中段與末段寫
- `propulsion` 動力：文字
- `launcher_type` 發射架：文字
- `fire_control_radar` 射控雷達：文字
- `reaction_time_s` 反應時間：數字，秒
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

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
- `warhead_type` 彈頭種類：文字
- `fuze` 引信：文字
- `guidance` 導引：文字。分中段與末段寫
- `off_boresight_deg` 離軸角：數字，度
- `propulsion` 動力：文字
- `launch_platforms` 發射平台：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `lam` 對地飛彈與巡弋飛彈（kind: `munition`）

`role` 選一個：`cruise` 巡弋飛彈、`agm` 空對地飛彈、`arm` 反輻射飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `speed_mach` 速度：數字，Mach
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字
- `guidance` 導引：文字。分中段與末段寫
- `accuracy_cep_m` 圓周誤差 CEP：數字，m
- `propulsion` 動力：文字
- `flight_altitude_m` 飛行高度：數字，m。巡航高度；末段高度寫進 text
- `launch_platforms` 發射平台：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `ballistic` 彈道飛彈與火箭（kind: `munition`）

`role` 選一個：`rocket` 多管火箭、`srbm` 短程彈道飛彈、`mrbm` 中程彈道飛彈、`icbm` 洲際彈道飛彈、`slbm` 潛射彈道飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `speed_mach` 速度：數字，Mach
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字
- `guidance` 導引：文字。分中段與末段寫
- `accuracy_cep_m` 圓周誤差 CEP：數字，m
- `apogee_km` 彈道頂點：數字，km
- `propulsion` 動力：文字
- `launch_platforms` 發射平台：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `bomb` 炸彈與導引炸彈（kind: `munition`）

`role` 選一個：`guided` 導引炸彈、`glide` 滑翔炸彈、`unguided` 無導引炸彈、`penetrator` 鑽地彈、`cluster` 集束炸彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字
- `fuze` 引信：文字
- `guidance` 導引：文字。分中段與末段寫
- `accuracy_cep_m` 圓周誤差 CEP：數字，m
- `launch_platforms` 發射平台：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `atgm` 反裝甲飛彈（kind: `munition`）

`role` 選一個：`infantry` 步兵反裝甲飛彈、`vehicle` 車載／直升機反裝甲飛彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `min_range_km` 最小射程：數字，km
- `speed_ms` 飛行速度：數字，m/s
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字
- `penetration_mm` 穿深：數字，mm
- `guidance` 導引：文字。分中段與末段寫
- `crew` 乘員：數字，人
- `launch_platforms` 發射平台：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `asw` 魚雷與反潛武器（kind: `munition`）

`role` 選一個：`torpedo-light` 輕型魚雷、`torpedo-heavy` 重型魚雷、`rocket` 反潛火箭、`mortar` 反潛迫砲與深水炸彈

- `range` 射程：數字，km。最大有效射程；有發射高度或彈種差異時寫進 text 與 note
- `speed_kn` 速度：數字，節
- `depth_m` 最大深度：數字，m
- `weight_kg` 全重：數字，kg
- `length_m` 長度：數字，m
- `diameter_cm` 彈徑：數字，cm
- `warhead_kg` 彈頭：數字，kg。整個彈頭或裝藥量，note 註明是哪一種
- `warhead_type` 彈頭種類：文字
- `guidance` 導引：文字。分中段與末段寫
- `propulsion` 動力：文字
- `launch_platforms` 發射平台：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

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
- `guidance` 導引：文字。分中段與末段寫
- `propulsion` 動力：文字
- `sensors` 感測器：文字
- `launch_method` 發射與回收：文字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `gun` 艦砲與火砲（kind: `system`）

`role` 選一個：`naval-large` 大口徑艦砲（100 mm 以上）、`naval-medium` 中口徑艦砲（57–76 mm）、`naval-small` 小口徑艦砲、`aircraft` 機砲、`howitzer` 榴彈砲與野戰砲、`aa` 高射砲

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
- `fire_control` 射控：文字

### `ciws` 近迫武器（kind: `system`）

`role` 選一個：`gun` 近迫砲、`missile` 近迫飛彈、`laser` 雷射近迫武器

- `caliber_mm` 口徑：數字，mm
- `range_gun` 最大射程：數字，km。註明彈種與仰角
- `rate_of_fire` 射速：數字，發/分
- `muzzle_velocity_ms` 初速：數字，m/s
- `ready_rounds` 待發彈藥：數字，發
- `weight_kg` 全重：數字，kg
- `guidance` 導引：文字。分中段與末段寫
- `reaction_time_s` 反應時間：數字，秒
- `ammo_type` 彈種：文字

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

### `sonar` 聲納（kind: `system`）

`role` 選一個：`hull` 艦體聲納、`towed` 拖曳陣列聲納、`dipping` 吊放聲納

- `band` 頻段：文字
- `detect_range_km` 偵測距離：數字，km。註明目標種類與高度
- `mode` 工作方式：文字
- `coverage` 涵蓋範圍：文字
- `weight_t` 重量：數字，t
- `role` 用途：文字

### `ew` 電子作戰與誘餌（kind: `system`）

`role` 選一個：`suite` 電子支援與干擾系統、`esm` 電子支援（偵收）、`jammer` 干擾機、`decoy` 誘餌與干擾絲

- `band` 頻段：文字
- `mode` 工作方式：文字
- `coverage` 涵蓋範圍：文字
- `weight_kg` 全重：數字，kg
- `ready_rounds` 待發彈藥：數字，發
- `role` 用途：文字

### `launcher` 發射器（kind: `system`）

`role` 選一個：`vls` 垂直發射系統、`canister` 固定式發射箱、`rail` 旋臂發射架

- `cells` 管數：數字，管
- `munitions` 可發射彈藥：文字
- `dimensions` 尺寸：文字
- `weight_t` 重量：數字，t
- `rate_of_fire_launch` 發射速率：文字
- `role` 用途：文字

### `tube` 魚雷發射管（kind: `system`）

`role` 選一個：`light` 輕型魚雷發射管、`heavy` 重型魚雷發射管

- `diameter_cm` 彈徑：數字，cm
- `cells` 管數：數字，管
- `munitions` 可發射彈藥：文字
- `dimensions` 尺寸：文字
- `weight_kg` 全重：數字，kg

### `engine` 動力系統（kind: `system`）

`role` 選一個：`gas-turbine` 艦用燃氣渦輪、`diesel` 柴油機、`nuclear` 核反應爐、`jet` 噴射發動機、`turboprop` 渦輪螺旋槳發動機

- `power_shp` 軸馬力：數字，shp
- `weight_t` 重量：數字，t
- `dimensions` 尺寸：文字
- `efficiency` 熱效率：文字
- `fuel` 燃料：文字
- `engine_type` 引擎種類：文字

### `ship` 水面艦（kind: `platform`）

`role` 選一個：`cruiser` 巡洋艦、`destroyer` 驅逐艦、`frigate` 巡防艦、`corvette` 巡邏艦與護衛艇、`fast-attack` 飛彈快艇、`battleship` 戰艦、`amphibious` 兩棲艦、`auxiliary` 輔助艦、`mine` 水雷作戰艦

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
- `propulsion` 動力：文字
- `power_shp` 軸馬力：數字，shp
- `radar` 雷達：文字
- `fire_control` 射控：文字
- `sonar_suite` 聲納：文字
- `ew_suite` 電子戰系統：文字
- `armament` 武裝：文字
- `aviation` 艦載機設施：文字
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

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
- `propulsion` 動力：文字
- `power_shp` 軸馬力：數字，shp
- `radar` 雷達：文字
- `fire_control` 射控：文字
- `sonar_suite` 聲納：文字
- `ew_suite` 電子戰系統：文字
- `armament` 武裝：文字
- `air_wing` 艦載機：文字
- `deck` 飛行甲板：文字
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `sub` 潛艦（kind: `platform`）

`role` 選一個：`ssn` 核動力攻擊潛艦、`ssbn` 彈道飛彈潛艦、`ssgn` 巡弋飛彈潛艦、`ssk` 柴電潛艦

- `displacement_sub_t` 水下排水量：數字，t
- `length_ship_m` 艦長：數字，m
- `beam_m` 艦寬：數字，m
- `speed_ship_kn` 航速：數字，節
- `speed_sub_kn` 水下航速：數字，節
- `depth_m` 最大深度：數字，m
- `endurance_days` 自持力：數字，天
- `crew` 乘員：數字，人
- `tubes` 魚雷管：文字
- `armament` 武裝：文字
- `sensors` 感測器：文字
- `propulsion` 動力：文字
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `aircraft` 定翼機（kind: `platform`）

`role` 選一個：`fighter` 戰鬥機（另填 `generation`：1、2、3、4、4.5、5、6）、`prop-fighter` 螺旋槳戰鬥機、`attack` 攻擊機、`bomber` 轟炸機、`tanker` 空中加油機、`patrol` 海上巡邏／反潛機、`aew` 空中預警機、`ew` 電子作戰機、`recon` 偵察機、`transport` 運輸機、`bizjet` 商務噴射機（軍用改裝）、`trainer` 教練機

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
- `propulsion` 動力：文字
- `thrust` 推力：文字
- `radar` 雷達：文字
- `armament` 武裝：文字
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `heli` 直升機（kind: `platform`）

`role` 選一個：`maritime` 海上／反潛直升機、`attack` 攻擊直升機、`utility` 通用直升機、`transport` 運輸直升機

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
- `propulsion` 動力：文字
- `radar` 雷達：文字
- `armament` 武裝：文字
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

### `vehicle` 裝甲車與戰車（kind: `platform`）

`role` 選一個：`mbt` 主力戰車、`ifv` 步兵戰鬥車、`apc` 裝甲運兵車、`spg` 自走砲、`mlrs` 多管火箭車、`spaa` 自走防空車

- `weight_t` 重量：數字，t
- `length_m` 長度：數字，m
- `width_m` 寬度：數字，m
- `height_m` 高度：數字，m
- `crew` 乘員：數字，人
- `max_speed_kmh` 最大速度：數字，km/h
- `road_range_km` 公路行程：數字，km
- `power_hp` 引擎馬力：數字，hp
- `main_gun` 主砲：文字
- `secondary_guns` 副武裝：文字
- `ready_rounds` 待發彈藥：數字，發
- `armor` 裝甲：文字
- `sensors` 感測器：文字
- `propulsion` 動力：文字
- `built_count` 建造數量：數字
- `unit_cost` 單價：文字。幣別＋年份＋來源口徑

<!-- SPEC:END -->
