# 給 agent：如何新增資料

這是 Let's gooooo 的三個子站。先看你有沒有 repo 權限，再選一條路。

| 要新增 | 規格書 |
|---|---|
| 戰例（一次交戰，逐分鐘重播） | <https://raw.githubusercontent.com/hgvf/hgvf.github.io/main/skills/lets-battle-json/SKILL.md> |
| 武器、感測器、平台 | <https://raw.githubusercontent.com/hgvf/hgvf.github.io/main/skills/lets-weapon-json/SKILL.md> |
| 整場戰役 | <https://raw.githubusercontent.com/hgvf/hgvf.github.io/main/skills/war-atlas-json/SKILL.md> |

**只能對話、沒有 repo**：讀規格書 → 查資料 → 交出一個 JSON 檔。使用者會到網站按「＋ 新增」→「2 貼上 JSON」→ 檢查 → 儲存。

**可以改 repo**：讀 `skills/lets-gooooo/SKILL.md`，用 `node lets-gooooo/tools/lets.mjs import 檔案.json` 寫入，再提交。

三條底線：

1. 規格表列出的欄位全部要處理；查不到就填 `null` 並寫出至少 2 個查過的地方。
2. 每個數字都有實際打開過的出處；不編造。
3. 推估的位置與時間要標「示意」；來源說法不一要並列。
