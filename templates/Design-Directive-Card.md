# Design Directive Card（可複用模板）

> 用法：複製本卡 → 換 `spec` 與四條指令 → 跑通道 → 過三道門 → 回填「前/後」欄。
> 指令必須是**祈使句**（把 X 改成 Y，因為 Z），不是提問；每條綁一個可跑驗收。

| 欄 | 內容 |
|---|---|
| 版本 / 器物 | `{{version}}` / `{{spec_path}}` |
| 角色一（科學家）指令 | {{directive_1}} |
| 角色二（編程大佬）指令 | {{directive_2}} |
| 角色三（設計師）指令 | {{directive_3}} |
| 角色四（教授）指令 | {{directive_4}} |
| 參數落點 | `assumptions.json` / `dna.json` / `specs/*.json` |
| 驗收門 | `reverse_projection_check.py` / `sdf_reverse_projection_check.py` / `rigor_scan.py` |
| 誠實邊界 | 顯式設計假設；UNSET 不填；非真人署名；非生產模型 |
| 不改清單（form-lock） | 九項鎖定 + 手性 + 已審母版 |
| 指導前 → 後 | 逐項數值對照，寫進 `docs/` |

## 四問降級為附註
四問（可證偽 / 可複跑 / 可辨 / 可教）不再是指導主體，只在「停」相用作**驗收覆核**：
指令執行完問一次「這條指令真的落地了嗎」，不過就退回參數層，不改公式湊數。
