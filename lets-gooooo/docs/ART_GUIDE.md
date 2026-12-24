# 換圖與換動畫

**把檔案放進 `lets-gooooo/art/` 對應的位置，跑一次 build，就換好了。** 不用改程式。沒放檔案的地方繼續用內建線稿；刪掉檔案就會變回來。

```bash
node lets-gooooo/tools/lets.mjs build
```

所有圖位、檔名與目前狀態，看[換圖清單](https://hgvf.github.io/lets-gooooo/art.html)。

| 位置（副檔名自選） | 用在 | 建議尺寸 |
|---|---|---|
| `weapons/<武器 id>` | 武器卡、詳細面板、每日三張 | 1200×600，去背 |
| `battles/<戰例 id>/cover` | 目錄卡片、每日三張、播放頁頁首 | 1600×800 |
| `battles/<戰例 id>/hit` | 命中特寫的艦體 | 1000×520，去背，水線在 y=330 |
| `platforms/<外型代號>` | 單位卡與交戰雙方 | 側視 400×112、俯視 400×130 的倍數，去背 |
| `effects/explosion` | 命中特寫的爆炸 | 正方形，去背動畫 |
| `models/<外型代號或種類>` | 3D 視角 | GLB，機頭／艦艏朝 +X |

- 靜態圖：SVG、WebP、PNG、AVIF、JPG。動畫：動態 WebP、GIF、WebM、MP4。
- 命中特寫、單位卡上的編號圖與爆炸是畫在 SVG 裡，動畫請用**動態 WebP 或 GIF**；武器圖與封面可以用影片。
- 外型代號就是戰例 JSON 裡的 `units.*.drawing`。種類是 `ship jet prop heli drone msl tank sam` 等。
- 換了 `platforms/` 的圖，編號位置可能會偏。編號座標在戰例 JSON 的 `drawings.<代號>.points`，用同一張圖的 400×112（或 400×130）座標改。
- `hit` 換圖後，`views.hit` 的 `labels`、`modules`、`impact` 也用 1000×520 座標對齊。
- 只放你有權使用的圖。作者與授權記在 `art/CREDITS.md`。
