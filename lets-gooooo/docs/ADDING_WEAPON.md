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
| 已查齊 `verified` | 每項規格都有數值與出處，或註明查過哪裡仍找不到 |

「已查齊」由程式判定，少一項都存不進去。

## 看規格與缺口

```bash
node lets-gooooo/tools/lets.mjs spec          # 所有分類
node lets-gooooo/tools/lets.mjs spec radar    # 雷達要查什麼
node lets-gooooo/tools/lets.mjs spec ship single   # 單一艘艦要查什麼
node lets-gooooo/tools/lets.mjs gaps          # 每一項還缺什麼
```

## 艦級要附逐艦名冊

艦級的 `ships` 要列出每個使用國的每一艘：艦名、舷號、狀態、所屬艦隊、母港、服役與除役日期。編制只寫來源載明的，查不到就留空。欄位與範例在 `skills/lets-weapon-json/SKILL.md` 的「艦艇：逐艦名冊與單艦」。

要增加分類或必填規格，改 `data/spec/weapon-spec.json` 後跑 `build`，網站、指令與 skill 會一起更新。
