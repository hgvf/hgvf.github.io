# 換圖與換動畫

**把檔案放進 `lets-gooooo/art/` 對應的位置，跑一次 build，就換好了。** 不用改程式。目前全站都是同一套像素圖，由 `tools/art/` 的 3D 模型算出來（見下方〈像素圖怎麼產生〉）。沒放檔案的地方會用內建線稿；刪掉檔案就會變回線稿。

```bash
node lets-gooooo/tools/lets.mjs build
```

所有圖位、檔名與目前狀態，看[換圖清單](https://hgvf.github.io/lets-gooooo/art.html)。

| 位置（副檔名自選） | 用在 | 建議尺寸 |
|---|---|---|
| `weapons/<武器 id>` | 武器卡、詳細面板、每日三張 | 1200×600，去背 |
| `spin/<武器 id>`（柏克級是 `spin/burke-<I、II、IIA、III>`） | 武器頁的 3D 模型，可以拖曳轉到任何角度 | `.bin`，由 `build.py --what spin` 產生；沒有自己的檔案時用 `class` 那一級的；都沒有就只顯示靜態圖 |
| `shapes/<武器 id>` | 同比例比較、清單縮圖 | 側視（飛機用俯視、機頭朝右），PNG，去背並**裁到貼邊**：圖寬會對應實際長度 |
| `cutaway/burke-<I、II、IIA、III>` | 柏克級拆解圖 | 1000×300 的倍數，去背，水線在 y=216 |
| `battles/<戰例 id>/cover` | 目錄卡片、每日三張、播放頁頁首 | 1600×800 |
| `battles/<戰例 id>/hit` | 命中特寫的艦體 | 1000×520，去背，水線在 y=330（潛航中的潛艦在 `views.hit.waterline` 另填海面高度） |
| `platforms/<外型代號>` | 單位卡與交戰雙方 | 側視 400×112、俯視 400×130 的倍數，去背 |
| `effects/explosion` | 命中特寫的爆炸 | PNG：12 格正方形橫向排成一條，依命中後的時間播放；或正方形的動態 WebP／GIF |
| `models/<外型代號或種類>` | 3D 視角 | GLB，機頭／艦艏朝 +X |

- 靜態圖：SVG、WebP、PNG、AVIF、JPG。動畫：動態 WebP、GIF、WebM、MP4。
- 命中特寫、單位卡上的編號圖與爆炸是畫在 SVG 裡，動畫請用**動態 WebP 或 GIF**；武器圖與封面可以用影片。
- 外型代號就是戰例 JSON 裡的 `units.*.drawing`。種類是 `ship jet prop heli drone msl tank sam` 等。
- 換了 `platforms/` 的圖，編號位置可能會偏。編號座標在戰例 JSON 的 `drawings.<代號>.points`，用同一張圖的 400×112（或 400×130）座標改。
- `hit` 換圖後，`views.hit` 的 `labels`、`modules`、`impact` 也用 1000×520 座標對齊。
- 只放你有權使用的圖。作者與授權記在 `art/CREDITS.md`。

## 像素圖怎麼產生

全站的圖來自 `tools/art/` 裡的 3D 模型（Blender 的 Python 模組 `bpy`），算圖後縮小、限制顏色、描一像素黑邊。同一個模型會產生武器圖、比較圖、單位卡和 3D 視角用的 GLB，所以風格與比例一致。

```bash
cd lets-gooooo/tools/art
```

```bash
python3.13 -m venv .venv && .venv/bin/pip install bpy==5.3.1 pillow numpy
```

```bash
.venv/bin/python build.py --only f-16c,burke
```

```bash
.venv/bin/python scenes.py cover hit --only sheffield-1982
```

| 檔案 | 內容 |
|---|---|
| `kit.py` | 材質、零件（機身、機翼、輪胎、桁架…）、算圖、轉像素 |
| `land_air.py` | 戰車、火砲、防空、飛機、直升機、無人機 |
| `modern.py` | 冷戰與現代的飛機、車輛、發射車與飛彈 |
| `ships.py` | 水面艦、航艦，以及戰例裡的潛艦。沿艦身的位置用比例：0 是艦艉，1 是艦艏 |
| `subs.py` | 其餘潛艦。一行一級：`sub('<id>', 長度, 半徑, sail=(後緣, 前緣, 高, 寬), …)`，可調尾舵、螺旋槳數、飛彈艙背 |
| `gear.py` | 飛彈、艦砲、雷達、發射架，以及戰例才會出現的物件（代號以 `_` 開頭） |
| `strike.py` | 攻擊機、加油機、轟炸機與它們的武器，以及第五批戰例的火砲、車輛與場景 |
| `strategic.py` | 洲際與潛射彈道飛彈。一行一款：`icbm('<id>', 長度, [(長度比例, 直徑, 顏色), …], nose=…)`，每個括號是一節 |
| `munitions.py` | 空對空、反艦、對地飛彈。一行一款，依外形選一個函式：`sw` 前翼格鬥彈、`wt` 尾控長條翼、`sea` 掠海反艦、`cru` 平直翼巡弋、`plane` 飛機外形、`put` 自訂 |
| `world.py` | 各國飛機與直升機。一行一款：`jet` 噴射機、`flanker` Su-27 系列、`big` 運輸機與轟炸機、`helo` 直升機、`like` 沿用既有機型改尺寸與塗裝；沿機身的位置用全長比例表示 |
| `fleet.py` | 各國驅逐艦、巡防艦、小型艦、輔助艦與海巡船艦。一行一級：艦體輪廓、上層建築、煙囪、桅杆與武器依序寫，長寬自動讀武器資料。雙體與三體船用 `cat` |
| `armor.py` | 各國戰車、步兵戰車、輪型甲車、自走防空砲、自走砲與火箭砲。一行一款：`tankm` 戰車、`trackm` 履帶車、`wheeled` 輪型車、`spaa` 防空砲、`spgm` 自走砲、`mlrs` 火箭砲；砲塔與底盤是共用零件，只改尺寸、砲長與迷彩 |
| `uav.py` | 無人機與遊蕩彈藥、陸基／艦載／機載雷達、干擾車與空投炸彈 |
| `arms.py` | 魚雷、反潛火箭、艦砲、機砲、防空砲與近迫武器 |
| `smallarms.py` | 步槍、機槍、衝鋒槍與肩射武器。`gun(L)` 裡 x 從槍托（0）量到槍口（L） |
| `support.py` | 運輸機、加油機、預警與巡邏機、教練機、運輸直升機與裝甲運兵車 |
| `engines.py` | 動力系統，一行一款：`j` 渦噴與低旁通渦扇、`f` 高旁通渦扇、`t` 渦槳、`s` 渦軸、`g` 艦用燃氣渦輪（畫在底座與排氣集管上，外罩近側拿掉）、`v` 柴油機、`q` 艦用反應爐 |
| `sensors.py` | 雷達與聲納。機鼻雷達一行一款：`n('<id>', 天線半徑, 掃描方式, …)`，把雷達罩往前拉開露出天線；艦用旋轉天線用 `flat` 平板、`mesh` 拋物網、`bar` 條狀、`cheese` 乳酪形、`matt` 床架形；艦艏聲納用 `b`（`bow`，聲納罩近側切開露出陣列），拖曳聲納用 `w_`（`tow`，絞盤、拖體與陣列） |
| `systems.py` | 電戰（干擾、偵察、誘餌）、作戰系統與資料鏈（`room` 作戰室主控台）、雷射武器、垂直發射模組、魚雷管、水雷與掃雷裝備 |
| `ground.py` | 狙擊槍（`bolt`）、衝鋒槍（`smg`）、手槍（`pistol`）、榴彈發射器（`ugl` 槍掛、`rgl` 轉輪、`agl` 三腳架自動）、迫擊砲（`mortar`）與牽引砲（`tw` 開架式、`single` 單腳架） |
| `build.py` | 產生 `weapons/`、`spin/`、`shapes/`、`platforms/`、`models/` |
| `scenes.py` | 產生戰例封面、命中特寫、爆炸、拆解圖，並印出標籤可以對齊的座標 |

### 新增武器時補一張圖

1. 潛艦、彈道飛彈與其他飛彈在 `subs.py`、`strategic.py`、`munitions.py` 加一行就好。其他依類別在上表對應的檔案加一個函式，用 `@model('<武器 id>', 長度公尺, …)` 標記。單位是公尺，機頭／艦艏朝 +X，尺寸照資料庫的長寬高。同型不同名的艦可以共用：`@model('type42 hms-sheffield hms-coventry', …)`。
2. 會在戰例出現的，加 `plat='<外型代號>'`，會一起產生單位卡圖與 3D 模型。
   - 3D 模型會自動產生，包含完整船體與底面。飛機的起落架艙門位置寫在 `build.py` 的 `DOORS`，船艦的螺旋槳、舵數量與艦艏聲納寫在 `ships.py` 的 `SCREWS`、`DOME`。網頁端的像素化、描邊與光線在 `weapons/spin.js`。
3. 跑 `build.py --only <武器 id>`，**打開圖檢查**，再跑 `lets.mjs build`。 有武器缺主圖、比較圖或 3D 時，它會提醒「還沒有畫圖」。一個模型寫兩個 id 時，3D 只會輸出第一個，外型相同也要分開寫。

全部重算時可以分四份同時跑：`build.py --part 1/4` 到 `4/4`，四核心約 10 分鐘。

### 新增戰例時補圖

在 `scenes.py` 加一個 `cover_…` 函式並登記到 `COVERS`（400×200 像素的畫面，用 `ramp`、`clouds`、`sea`、`smoke`、`boom` 和 `sprite` 拼），再把被命中的單位登記到 `HITS`。印出來的座標拿去填 `views.hit` 的 `labels`、`modules`、`impact`。
