# 新增戰例說明書

## 最快的方法：交給 agent

1. 到[戰例重播](https://hgvf.github.io/lets-gooooo/replay/index.html)按「＋ 新增戰例」，填戰例名稱與日期。
2. 按「複製指令」，貼給任何能上網的 agent。
3. 拿到 JSON 後回同一個視窗，切到「2 貼上 JSON」，按「檢查」。錯誤會指出是哪個欄位，直接把訊息貼回給 agent 修。
4. 按「預覽」，從頭播一次。
5. 登入後按「儲存」，網站立刻看得到，隔天會自動存進 GitHub。

「待新增」清單上的戰例，按「請 agent 新增」會帶好名稱。

## 自己寫

1. 複製 [`battle-template.json`](battle-template.json)，它是一份內容虛構、但可以直接播的最小戰例。
2. 改 `id`、標題、日期、國家與地點。
3. 先放單位與航跡（`units`），再放事件（`events`），這時已經能播。
4. 逐步加上戰術俯視、側視剖面、3D、命中特寫、戰報圖。沒寫的視角，頁面會自動收起。
5. 檢查與匯入：

```bash
node lets-gooooo/tools/lets.mjs import 我的戰例.json
```

所有欄位的說明在 [`skills/lets-battle-json/SKILL.md`](https://github.com/hgvf/hgvf.github.io/blob/main/skills/lets-battle-json/SKILL.md)，完整範例是 [`sheffield-1982.json`](../data/battles/sheffield-1982.json)。

## 完成度

| 等級 | 需要 | 頁面看得到 |
|---|---|---|
| 基本 | 必填欄位＋全域圖 | 時間軸、地圖、單位狀態 |
| 完整 | 五個視角＋交戰雙方＋戰報圖 | 和謝菲爾德號一樣 |

## 新增後會自動發生的事

- 目錄的地圖、國家、年代、戰爭、武器篩選都會出現這一場。
- 從隔天起排進每日三張；遇到週年日會優先出現。
- 單位卡與武器卡連到武器資料庫。戰例裡有、資料庫沒有的，檢查時會提醒。

## 換這一場的圖

封面放 `art/battles/<id>/cover.png`，命中特寫的艦體放 `art/battles/<id>/hit.png`；兩張都用 `tools/art/scenes.py` 產生，才會跟其他戰例同一種像素風格。詳見 [換圖說明](ART_GUIDE.md)。

## 陸戰、空襲與潛艦的額外欄位

- 船艦要在重播中轉向：`units.*.headings`。
- 潛艦戰：`views.prof.depth_max`；命中左舷時 `views.hit.mirror`；魚雷 `approach.straight`。範例：`data/battles/belgrano-1982.json`。
- 陸戰：`views.prof.unit:"km"`、`no_horizon`、`overlays` 的 `terrain`。範例：`data/battles/73-easting-1991.json`。
- 空襲固定目標：`units.*.pos` 加 `label_prof`。範例：`data/battles/opera-1981.json`。
- 戰報圖例擋到交戰點：`report.legend_at`。

欄位說明以 [skill 規格](../../skills/lets-battle-json/SKILL.md) 為準。
