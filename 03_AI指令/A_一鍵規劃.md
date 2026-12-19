# A｜教材整合與五項摘要

先 grill me 逐題釐清並取得使用者確認，才整併五項摘要；供團隊查看後打包送審。

```text
請執行 A 段：教材整合與網站規劃。

教材呈現與網站製作限制
更新日期：2026-12-18

後續教材呈現與網站製作，僅得依現有內容整併、編排與呈現；所有用字、用詞、語句與內容，不得擅自創作、新增、改寫、換詞或補寫。

流程名稱、編號、題目、選項、答案、解析、圖說、導覽、按鈕及操作提示均適用。
整併須保留原文語句、原意及原有條件，不得以片段拼接成新語句。
缺漏或矛盾先回報內容提供者確認，不得自行推論或補足。
本限制適用所有表格、教材、素材與網頁，以及人工或AI工具參與的製作流程。

五項摘要僅可摘錄及整併現有原文，不得濃縮改寫或補寫新內容；來源不足列待補。

封裝包位置：〔填寫〕
教師教材資料位置：〔填寫；部分原公版也可以〕
專案位置：〔填寫新資料夾或既有專案〕

先讀團隊操作者手冊.md、01_講解與流程/11_一鍵工作流程與共同開發.md、tools/plan-summary-schema.json，以及專案規則、work/專案狀態.json、變更紀錄與實際審核回覆。沿用已確認決定，不把狀態字串當核定。
必要 Skills：04_Skills/teaching-material-intake/SKILL.md、04_Skills/grill-and-plan-zh-tw/SKILL.md 及其 references。未安裝時直接讀取包內文件工作，不宣稱已安裝或呼叫不存在的工具。能力不足如實記錄，繼續能獨立完成的工作。
UI 契約 three-zone-20261218 只固定「左側導覽＋中央翻頁教材＋右側助教」與自適應左右分頁；official-template-20261007 為程式來源版本，不要求參考站外觀相同。A 只整合、規劃與寫文件；實際 UI 預覽留 B，完整網站及功能驗收留 C。原始教材與正式 UI 快照不改寫。
最新教學範例以 06_原始公版與範本/範例索引.json、流水線文件對照.csv 及 最新範例說明.md 為準。原件在 06_原始公版與範本/光的干涉與繞射：01–08、09多模態輔助教材/素材/09A_多模態輔助教材素材清單.docx、09多模態輔助教材/腳本圖片/09B_多模態輔助教材需求腳本.docx、AI_Ready_Data_資料表.docx。04 的實際檔名是 04_延伸學習資源（新）.docx。AI Ready 是欄位草案，L 編號與原檔名保留，工程 ID 另建對照；缺少的圖像腳本不以舊版補成已交。十月舊站只參考整合方法。若本案使用其他教材，以本案實際來源為準。

一、先盤點原件，不先整併摘要
先讀核心文本、教案、題目、答案及實際素材，記錄來源與影響規劃的真正缺漏、矛盾及待選的實作方式。原件已有內容自行查核，不要求團隊重填。
新案可用 tools/init_project.py 建立空白工作區；此時只做來源盤點、缺口清單及問答紀錄，不填五項摘要、課程結構或 R01–R08 的整併結果，不寫網頁。

二、必須先用 grill me 逐題釐清並取得使用者確認
A 階段必須先實際使用 grill-and-plan-zh-tw（grill me）逐題釐清，每次只問一題並等待回答；取得使用者明確確認後，才能整併五項摘要。未確認先停下，不能只列 Skill 名稱、先填摘要或代填確認。
1. 實際讀取並依 grill-and-plan-zh-tw/SKILL.md 與 references 工作，不把讀過文件或列出名稱當成已執行。
2. 每次只提出一個實質問題，先附原文與來源定位，再指出缺漏、衝突或技術選擇，等待使用者回答後才問下一題。教材缺漏只請內容提供者補原文，不提出新目標、活動、題目、答案、文案或素材草案。
3. 問答另用 CL01、CL02 編號，教材 Q1–Q7 等原編號保留。記錄每題問題、來源、回答原文與回答證據位置；未回答不得自填。若盤點沒有缺口，仍以一題核對既有來源、範圍與限制，不捏造問題，也不直接跳過。
4. 逐題完成後，呈現釐清結果與仍待提供者補件的項目，請使用者明確確認「釐清結果已確認，可以整併五項摘要」。只確認將缺件保留待補，不授權 AI 補寫；不能把貼 A 指令、沉默、時間經過、查看摘要或過去另一版本的通過當成這次確認。
5. 尚未取得明確確認就停止，next_action 記「等待 grill me 逐題回答／釐清結果確認」，維持 planning 與 reviews.plan.pending。可保存來源盤點與釐清問答，但不能先產出五項摘要、送審指紋或送審包。
釐清紀錄須附每題問題、來源定位、使用者回答原文與證據位置，以及確認人、日期、確認原文與證據位置；與本次專案及版本相符後，寫入摘要 JSON 的 clarification。來源或範圍改變須重新釐清受影響事項並確認；既有有效紀錄可接續，不重問相同問題。

三、確認後才依原文整併五項摘要
先核對第二步的真實確認紀錄；未確認不得執行本步。依 tools/plan-summary-schema.json 的新版 schema_version=2 與工作區內的 A階段整合摘要.json 格式，產生 work/規劃成果/A階段整合摘要.json。project、version、owner 由既有專案資料帶入，不另要求使用者手填代號或版本；新案沿用初始化的 draft-001。退修或摘要內容變更時由 Cowork 自動遞增內部 version，重新核對受影響的釐清及團隊確認，不把舊確認換版冒用。clarification 必須保留真實逐題問答及確認原文，skill=grill-and-plan-zh-tw、status=confirmed，project／version 與本次摘要一致；不得由 AI 代填。確認後才完成來源盤點.md、缺口與決策.md、課程結構.json、素材清單.csv 及同一 R01–R08、R10。summary 逐項摘錄原文並附檔名與頁／表／欄位定位；不得以自己的話摘要。來源沒有的項目寫「待補：缺少項目與影響」，不得為填滿五項而補寫：
1. content_structure：教材內容架構。核心概念、章節順序、對象與先備，以及課堂／課後範圍。
2. teaching_flow：教學活動安排。各階段教師與學生做什麼，保留原有流程名稱、編號與時間，不自行估計或重排教學環節。
3. learning_tasks：學習單／學習活動。任務、學生作答或成果，以及與學習目標的對應與檢核方式。
4. media_scripts：多模態素材與腳本。用在何處、用途、代表檔名或素材 ID、畫面／操作順序；只採用已提供的素材與腳本；缺少者列待提供，不自行生圖、配音、寫字幕或補腳本。
5. web_interactions：網站架構與互動功能。入口、頁面串接及「學生操作→系統回應」；僅整併原件及既有公版的操作需求與文字，不新增教學互動、回饋或介面用語；需求不足列待補。這是原有需求對照，不宣稱功能已實作或測試。
pending_decisions 只列缺件、衝突與需審核者決定事項；沒有則寫「無」。保留未知及草案性質，不能補造為已確認。
team_review 是保留欄位，status 保持 pending，其餘留空；不由 AI 或網頁新增核對紀錄。執行 python3 tools/plan_summary.py --project 專案位置，由同一份 JSON 產生規劃摘要.md。09_示範走讀/A階段整合摘要_示例.json 僅示範「來源定位＋原文摘錄」格式，不提供改寫或另訂教學內容的授權。

四、交付摘要供查看，再以打包 Prompt 送審
交付摘要 JSON 與閱讀用規劃摘要.md。團隊可在「製作團隊：送審 → A 摘要查看」上傳 JSON，閱讀釐清紀錄、五項摘要與待補事項；網頁僅供查看，不改內容、不填核對人、不下載核對 JSON。此時 next_action 記「查看摘要後執行 A 打包 Prompt」，保留 planning 與 reviews.plan.pending，停下等待團隊執行打包指令，不等待核對後 JSON。
製作者可直接在打包 Prompt 的「需審核者評估的問題」空白區填寫，執行時將填寫原文收入 review/送審補充_製作者待評估問題.md，並隨本次審核資料 ZIP 顯示給審核者；留白就不收錄，不代寫問題或判定。這是審核補充，不新增或改寫教材內容。
打包時先校驗 grill me 真實確認、摘要格式、內部版本及 JSON／Markdown 一致；team_review 為保留欄位，維持 pending 即可，不要求網站簽核。摘要或來源變更須重新釐清受影響事項並取得相應確認，由 Cowork 遞增內部版本，不改已提交的舊包。
更新製作者 checklist、同一審核書與缺口資料。A 的主要送審摘要就是規劃摘要.md，不另要求團隊重填 review/製作者送審摘要.md。以同一版本執行 tools/fingerprint_project.py --project 專案位置 --stage plan --version 摘要內部版本 --output review/submissions/A_摘要內部版本 固定本次規劃，再依 13_送審與分離交付/README.md 和 03_AI指令/13_打包送審與接收回覆.txt 用 package_submission.py 產生成果 ZIP＋審核 ZIP，並用 verify_submission.py 校驗。打包版本由工具讀取 A JSON，不另手填 --version；正式審核入口為本網站 #review-plan。
審核包首先展開五項整合摘要及製作者填寫的待評估問題（如有），詳細來源、R01–R10 與 checklist 作附件。工具仍攔截缺少 grill me 問答或使用者確認、版本不符及 JSON／Markdown 不一致；能打包不代表內容核定。
打包完成設 waiting_plan_review，正式審核維持 pending。交「A 規劃成果 ZIP＋A 審核資料 ZIP」及審核網址給審核者，製作者不填通過或退修。規劃核定且負責人另啟動 B 才做 UI；不自動跨段或發布。

【A 產出格式｜依既有 A 要求，完整欄位對照】
本格式只完整列出既有 A 產出要求，不新增 A 階段工作；schema_version 固定為 2。
實際交付 JSON 使用 output_template 的結構；不要把規格檔的 fields、help 等說明欄位當成 A 產出。
空白格式的 clarification.status=pending；實際釐清並取得使用者確認後，才能填 confirmed 及真實問答、確認原文與證據位置。
每題使用 questions 內示範的五個固定鍵；不得自訂替代欄位名稱，或補造回答及確認。
clarification.project／version 與最外層 project／version 相同；version 為本次專案送審版本，不是封裝包版本。
五項摘要與待補事項依原文整併；沒有資料留待補，不自行新增教材。
A JSON 須包含 clarification、summary 及保留欄位 team_review；新版 team_review.status=pending，其餘保留欄位留空，不另要求團隊確認或下載 JSON。
網頁僅上傳查看既有釐清紀錄與摘要，不改寫、不更新 team_review、不匯出 JSON。製作者可在打包 Prompt 選填需審核者評估的問題，原文收入審核資料 ZIP。

{
  "schema_version": 2,
  "kind": "teaching-plan-summary",
  "project": "",
  "version": "",
  "owner": "",
  "clarification": {
    "skill": "grill-and-plan-zh-tw",
    "status": "pending",
    "project": "",
    "version": "",
    "questions": [
      {
        "id": "",
        "question": "",
        "source_refs": "",
        "answer_quote": "",
        "answer_evidence": ""
      }
    ],
    "confirmed_by": "",
    "confirmed_at": "",
    "confirmation_quote": "",
    "confirmation_evidence": ""
  },
  "summary": {
    "content_structure": "",
    "teaching_flow": "",
    "learning_tasks": "",
    "media_scripts": "",
    "web_interactions": "",
    "pending_decisions": ""
  },
  "team_review": {
    "status": "pending",
    "reviewer": "",
    "reviewed_at": "",
    "content_sha256": ""
  }
}
【A 產出格式結束】
```
