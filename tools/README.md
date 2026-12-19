# 工具說明（v1.5）

工具使用 Python 3 標準函式庫，不會連線、安裝套件、核定或發布。交給 agent 執行即可。

## A 段初始化

```sh
python3 tools/init_project.py --destination "/你的專案/新教材" --name "教材名稱"
```

目的地需在封裝包外且為空；已有專案只接續，不覆寫。建立工作區、規劃 JSON／CSV 空表、同一審核書及公版 manifest。**不建立網頁預覽**，B 段才從正式公版複製到 work/UI預覽。

## 三段固定附件

```sh
python3 tools/fingerprint_project.py --project "/你的專案/新教材" --stage plan --version "plan-001" --output "review/submissions/plan-001"
python3 tools/fingerprint_project.py --project "/你的專案/新教材" --stage ui --version "ui-001" --output "review/submissions/ui-001"
python3 tools/fingerprint_project.py --project "/你的專案/新教材" --stage site --version "site-001" --output "review/submissions/site-001"
```

一次只執行本段那一行。plan 必須先有 grill me 逐題問答與使用者明確確認原文；舊摘要不會自動升成已確認。另需要 work/規劃成果 的來源盤點.md、缺口與決策.md、課程結構.json、素材清單.csv、規劃摘要.md 五個非空檔，另須完整 A階段整合摘要.json，版本及 JSON／Markdown 內容一致。ui 需要 work/UI預覽 的 HTML，另收錄存在的 work/UI對照與差異.md、work/UI驗證。site 需要 site 的 HTML，另收錄存在的 work/成品驗證。工具只檢查檔案存在與完整性，不評判內容是否足以核定。

每次使用新的 review/submissions 目錄，工具複製內容與當時審核書作固定快照並計算 SHA-256。

```sh
python3 tools/fingerprint_project.py --project "/你的專案/新教材" --verify "review/submissions/ui-001/manifest.json"
```

verify 核對目前段落檔案與固定快照的雜湊，新增／刪除／修改都會指出。工作中的審核書可繼續填 R10，不改已提交快照。這不是數位簽章或批准，真實審核回覆與版本仍是必要證據。舊 v1.1 manifest 可讀，但舊 approved 不自動轉成三段核定。

## 素材與封裝檢查

```sh
python3 tools/check_materials.py --csv "/你的專案/新教材/work/規劃成果/素材清單.csv" --base "/你的專案/新教材/input"
python3 tools/check_package.py
```

素材檢查包含正式 12 欄、素材 ID／單元／小節／類型及本機檔案；出處與實際授權、外部 URL、插入完整性及學科正確另查。封裝檢查核對最新 87 個來源檔、11 份 Word、36 項素材索引，另檢查舊資料、12 正式 UI 原件、工作版差異、連結及 skill ZIP。

- `python3 tools/extract_docx.py INPUT_PATH OUTPUT.json`：只擷取正文與表格，圖片／公式另核對，不覆寫既有輸出。
- `python3 tools/render_reading.py`：重建 Markdown 閱讀版、三段入口與圖表總覽。

## v1.3 操作者工作台與可填表單

`render_reading.py` 重建文件總覽、閱讀版與工作台；`render_operator.py` 將 A/B/C 原始 TXT、form-definitions.json、驗收表項目及 checklist 內嵌，離線不用 fetch。表單 HTML 舊連結導向可填入口。修改表單欄位後重建並實測備份相容性。

初始化也複製空白 checklist、驗收表與送審摘要至 review。表單暫存只是瀏覽器草稿，下載檔案仍須由操作者放入專案；不更新狀態或審核決定。

## v1.4 分離送審工具

`package_submission.py` 產生兩個自足 ZIP 與交付清單，不依賴舊專案路徑即可轉交。`verify_submission.py` 可直接檢查 ZIP 及審核回覆，無須解壓或安裝套件。`submission-review.tpl` 是審核入口，會內嵌本次資料，支援離線回覆下載、草稿與成果 ZIP SHA-256 比對。詳見 [檔案交付說明](../13_送審與分離交付/README.md)。舊 fingerprint_project.py 保留專案內快照功能。


## 最新範例同步與流水線

```sh
python3 tools/sync_example.py --source "/最新公版/光的干涉與繞射"
python3 tools/sync_example.py --check --source "/最新公版/光的干涉與繞射"
```

同步保留來源結構及原內容，排除 .DS_Store、Word 鎖定檔與版本庫；只更新包內最新範例，不修改來源。先按 tools/example-config.json 核對必要文件，再複製原件、更新索引、正文與表格文字資料、兩份 CSV 與範例入口。`--check` 只讀核對。

`範例索引.json` 包含實際路徑、SHA-256、L01–L36、附件引用對照、缺件及同內容重複檔。`流水線文件對照.csv` 是原文件與 AI Ready 表號的製作參考；`AI_Ready_Data_資料表.docx` 是欄位草案，不能直接當成已填物理教材。`來源素材對照.csv` 保留原 L 編號；另在規劃中建立工程素材 ID 與落點。

初始化練習專案可加 `--example`：

```sh
python3 tools/init_project.py --destination "/你的專案/光學練習" --name "光學練習" --example
```

最新原件複製到 input/光的干涉與繞射，來源索引與文件對照放到 work/規劃成果；不建立 UI，也不改為已核定。

```sh
python3 tools/build_release.py
```

重建閱讀頁、工作台、Skill ZIP 與 SHA256SUMS，再檢查並產生 v1.7.12 工作包。為避免重複夾帶十月網站，下載包的歷史網站入口指向線上快照；儲存庫中的 77 個原站檔仍保留，最新 87 個來源檔完整入包。


## v1.7：A 先釐清確認，再整併五項摘要

`plan-summary-schema.json` 是五項摘要的欄位與說明來源，表單、指令與打包依此對齊。

1. Cowork 必須先用 grill me 每次一題、等待回答，最後取得使用者對釐清結果的明確確認；之後才依原文整併五項摘要，不補寫。
2. A階段整合摘要.json 使用 schema_version=2，clarification 附真實逐題問答、來源、回答與確認原文及證據位置。team_review 為保留欄位維持 pending；產生閱讀版供團隊查看，格式示例未確認不能直接送審。
3. 網站僅上傳查看，不再填確認或下載 JSON。製作者可在打包 Prompt 空白區選填待評估問題，隨審核 ZIP 呈現；規劃摘要.md 仍為唯一主摘要。

```sh
python3 tools/plan_summary.py --project "/你的專案/新教材"
```

查看內容涵蓋教材名稱、版本、製作者、五項摘要與待決事項。打包工具固定內容指紋；查看不代表核定，也不寫入新的 team_review 紀錄。

A 的 fingerprint_project.py／package_submission.py 仍檢查 grill me 真實問答及使用者確認、同版本與 JSON／Markdown 一致；不要求網站團隊確認。審核包先展開五項摘要與本次製作者待評估問題（如有），其他附件收合。B／C 的摘要與驗收表由 Cowork 產生。

## A 產出格式對齊

A 原本的流程與產出要求不變，摘要格式仍為 schema_version=2。完整欄位只維護在 plan-summary-schema.json 的 output_template，sync_plan_contract.py 同步產出空白格式、專案範本、格式示例及 A prompt 的欄位對照；Python 與網頁依同一欄位清單檢查。

```sh
python3 tools/sync_plan_contract.py --check
python3 tools/plan_summary.py --project "/你的專案/新教材" --check-only
```

第二個指令只驗證 A 成果，不改檔、不代填紀錄。供團隊查看的第一份 JSON 就須含真實釐清紀錄與摘要；網頁不補寫 A 內容。本站不再提供全部表單備份／還原；摘要匯入欄不接受其他用途的 JSON。


## 角色與自動送審參數

製作團隊使用 #submit-A／#submit-B 打包入口；審核者使用 #review-plan／#form-submission-B 匯入審核 ZIP，再配對成果 ZIP、下載回覆交回團隊。package_submission.py 的 --project-id／--version／--output 為可選內部參數；省略時由工具自動處理。A 沿用本次摘要 JSON 版本，B／C 依各段歷次交付自動遞增，不要求操作者手填。舊下載包用既有參數，由 Cowork 自動帶值，格式不變；tests/test 名稱帶 TEST_ONLY 的資料不作正式核定。


## v1.7.12 完整下載包同步

版本以 build_release.py 的 VERSION 為準，工作台與閱讀頁使用同一版本。建置會核對每個封裝檔的 SHA-256、解壓後重新檢查及執行 A／B 整合測試，並逐檔比對 03_AI指令、04_Skills 與 tools 是否和網站來源完全一致。下載檔名含版本，避免沿用舊檔快取；壓縮包不含歷史下載包，十月網站仍作線上參考。

B 的 review/送審補充_可選擴充功能.md 若存在，package_submission.py 自動放入審核資料 ZIP 的審查文件與 review_documents，並以 primary 文件讓現有網站／離線閱讀頁預設展開。無檔案時不增加必填；原檔、固定文字、快照與完整性清單同樣校驗。

製作者待評估問題（選填）：製作者直接在打包 Prompt 的空白區自行填寫。執行打包時將本次填寫原文存為 review/送審補充_製作者待評估問題.md，並加 --producer-questions-file review/送審補充_製作者待評估問題.md；審核資料 ZIP 的「審查文件」會收錄，審核者在既有「查看成果與證據」直接讀到全文。留白就不帶此參數，也不沿用舊問題檔。不由 AI 代寫、摘要或作結論，不把問題加入教材；C 如有填寫只隨整包交付，不新增網站審核。

【A 待補事項逐項敘述規則】
1. 每項保留編號並寫明具體問題名稱，依序交代「回查位置」「具體缺失或矛盾」「需要處理」；已確認內容、目前限制或補正前處理須明記。不要只寫「某素材待補」或「文件不符」。 已決定不做者說明已確認狀態與限制，條件式者說明適用條件，不為湊缺失欄位捏造問題。
2. 回查位置須讓製作者能找到原件：寫來源檔名或可辨識的代號與名稱、第幾表、第幾列、欄位名稱或原句；素材另附ID、檔名與使用頁面／操作位置。沿用定位原義，不把段落號自行換成頁碼。表外需求明寫「未列於表中」並指向釐清紀錄、畫面或實作需求。
3. 矛盾須並列兩邊的來源位置及原句／實際內容，說明哪一處不一致。缺原文、缺實際畫面證據或表號／列號互相不符時，明寫「未附原句」「尚未回查原件」「定位待確認」；不得猜出差異、捏造引文、補造欄位或直接判定更正內容。
4. 處理方式寫清楚誰需補交、確認或更正什麼，以及目前採用方式或補正前如何處理；沿用真實釐清決策，不把製作端推測、暫排或未實作畫面寫成已確認需求或已發生的網頁錯誤。
5. 分清「實際缺件」「文件與素材不一致」「表外呈現或需求未定」「本版已決定不做」「需要才補的條件式項目」。部分資料已有就寫明已有及尚缺部分；已決定不做不再列成本版必補功能，條件式項目先確認是否適用。
6. 沿用本案已確認清單的編號與關聯，同一點涉及多個表格或不同問題時分句逐一對應，不擅自拆改已確認清單；沒有既定清單時按實際問題編號，不套用範例的固定點數。
7. 本欄只依已查得的事實整理缺失說明，引用的教材原句仍逐字保留；不授權新增或改寫教材、題目、答案、圖說、替代文字或介面文案，也不由AI代寫補正內容。
8. 如實註明查核範圍與尚未查核的位置；未列出的內容不代表已通過。逐項查核後確實無待補才寫「無」，未查核不能寫成無問題；pending_decisions仍為文字，不另造JSON欄位或改成陣列。
【A 待補事項規則結束】

【A 人工查核回報規則】
A人工註記是製作者完成事實查核，並讀完「需要審核者決定」事項後的手工回報區。可回報與摘要不同的查核結果，或對待審事項的不同解讀、補充意見；填寫時附對應項目編號、回查位置與依據。只逐字收入製作者本人填寫的原文，AI不代寫查核結果或意見，不自動覆寫A摘要，也不把回報當成審核結論。留白就略過、不帶入舊註記；仍隨本次審核資料ZIP供審核者閱讀。
【A 人工查核回報規則結束】
