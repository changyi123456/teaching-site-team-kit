# Cowork 設定與能力檢查

查閱日期：2026-10-07。介面可能依帳號、版本、組織設定與功能推出進度不同；以實際可用能力為準。

Cowork 可執行雲端工作；存取本機資料與瀏覽器時，需有可連線的桌面端。部分新介面已合併 Chat 與 Cowork，沒有獨立切換按鈕。參考 [Cowork 官方說明](https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork)。

先執行 [首次設定指令](../03_AI指令/0_首次設定與Skills就緒.md)，預設讀取包內文件工作。A／B／C 不依賴預裝自訂 skills；原生安裝為可選，不能假定單一 prompt 可以操作帳號安裝介面。

## 安裝本包 skills（可選）

1. 開啟 Claude 的 Customize → Skills，確認帳號允許 skills 與程式執行／檔案建立。
2. 依介面選擇新增／Upload a skill，逐一上傳 `04_Skills/安裝用ZIP/` 的 5 個 ZIP。
3. 每個 ZIP 都以單一 skill 資料夾為根，內有 `SKILL.md`。不要將整份教材封裝包上傳成一個 skill。
4. 啟用後，用小型資料測試它是否依規則工作；讀不到專案資料夾時要重新提供資料。

官方參考：[使用 skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude)、[自訂 skill 格式](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)。

## 開案能力表

| 能力 | 請 AI 實際確認 | 不可用時 |
|---|---|---|
| 讀取檔案 | 列出已讀檔名與內容範圍 | 製作者上傳所需檔案或抽取文字 |
| 建立／下載檔案 | 寫一份專案狀態紀錄並交付 | 回傳完整內容由製作者存檔；不得說已寫入 |
| 執行 Python/JS | 回報實際環境與限制 | 依範本編輯檔案，由製作者做檢查 |
| 預覽網站 | 實際開啟並操作 | 下載網站，由製作者在瀏覽器檢查 |
| 手機檢查 | 可調整視窗或模擬尺寸 | 製作者用手機或開發者工具檢查並回填 |
| GitHub 發布 | 確認登入、目標儲存庫與核定版本 | 製作者依發布指南手動操作 |

Skill 提供工作規則，不會自動新增瀏覽器、GitHub、圖片生成或雲端儲存能力。文件處理可使用 Cowork 實際內建能力；只能使用已提供的圖像、影片、文字與替代素材；缺件回報內容提供者，不以生圖、改寫文字或新腳本替代。

本封裝包由 Codex 建立與本機驗證；沒有替使用者登入 Claude 安裝，也沒有宣稱已在 Cowork 帳號內完成整套驗證。
