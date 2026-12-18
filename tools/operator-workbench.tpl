<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="團隊教材網站製作：準備教材、選擇 A 規劃／B UI／C 完整網站，再複製指令。"><title>團隊工作台｜教材網站製作</title>
  <link rel="icon" href="tools/team-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="tools/operator.css?v=contract-20261218">
  <script id="operator-data" type="application/json">__OPERATOR_DATA__</script>
  <script id="forms-data" type="application/json">__FORMS_DATA__</script>
  <script src="tools/operator.js?v=contract-20261218" defer></script><script src="tools/plan-clarification.js?v=contract-20261218" defer></script><script src="tools/plan-contract.js?v=contract-20261218" defer></script><script src="tools/plan-review.js?v=contract-20261218" defer></script><script src="tools/review-zip.js?v=contract-20261218" defer></script><script src="tools/package-review.js?v=contract-20261218" defer></script>
</head>
<body>
<a class="skip" href="#main">跳至操作內容</a>
<header class="topbar"><a class="brand" href="#workflow">教材網站・團隊工作台</a><span>工作包 v__KIT_VERSION__ · 網頁 2026.12.18</span><a class="library-link" href="文件總覽.html">完整文件</a></header>
<div class="workbench">
  <aside class="rail" aria-label="工作台導覽">
    <div class="rail-title">這次要做什麼？</div>
    <nav><a href="#workflow" data-view="work">開始製作</a><a href="#review" data-view="review">製作團隊：送審</a><a href="#reviewer" data-view="reviewer">審核者：審核</a><a href="#setup" data-view="setup">首次設定</a><a href="#resources" data-view="resources">最新範例與素材</a></nav>
    <div class="rail-note"><strong>A → 審核 → B → 審核 → C</strong><p>每次只做一段。完成送審，核定後再啟動下一段；發布另行授權。</p><a href="團隊操作者手冊.html">操作說明</a></div>
  </aside>
  <main id="main" tabindex="-1"><aside id="content-use-rule" class="content-use-rule"><strong>教材呈現與網站製作限制</strong><p>後續教材呈現與網站製作，僅得依現有內容整併、編排與呈現；所有用字、用詞、語句與內容，不得擅自創作、新增、改寫、換詞或補寫。</p><a href="00_內容使用與網站製作限制.txt">適用範圍與缺漏處理</a></aside>
    <section class="intro" id="start" data-screen="work" aria-labelledby="intro-title">
      <p class="eyebrow">把教材做成網站，從這裡開始</p><h1 id="intro-title">選一段，複製指令。</h1>
      <p class="lead">先下載並解壓縮，讓 Cowork 讀取封裝包與教材。</p>
      <div class="quick-actions"><a class="download-kit" id="kit-download" href="downloads/teaching-site-kit-v__KIT_VERSION__.zip" download>下載工作包 v__KIT_VERSION__</a><a href="#resources">看最新教學範例 ↗</a></div>
      <p class="small">下載包內的 Prompt、Skills 與工具已和本網站同步。第一次使用，先完成<a href="#setup">首次設定</a>；已設定可直接選下方段落。</p>
      <details class="project-settings"><summary>填入資料夾位置（選填，會帶入指令）</summary><div class="settings-fields">
        <label>封裝包位置<input id="kit-path" type="text" autocomplete="off" placeholder="解壓縮後的資料夾"></label>
        <label>教師教材資料位置<input id="materials-path" type="text" autocomplete="off" placeholder="你的教材資料夾，或按下方使用本包範例"></label><button class="secondary" id="use-example" type="button">使用本包最新範例</button>
        <label>專案位置<input id="project-path" type="text" autocomplete="off" placeholder="A 新建；B、C 沿用同一專案"></label>
      </div><p class="small">留白可在 Cowork 補填；本頁不讀取資料夾，重新整理後不保留路徑。</p></details>
    </section>

    <section id="workflow" data-screen="work" aria-labelledby="workflow-title">
      <h2 id="workflow-title">這次做到哪一段？</h2>
      <div class="stage-tabs" role="tablist" aria-label="選擇本次工作段落">
        <button id="tab-A" role="tab" aria-selected="true" aria-controls="stage-panel" tabindex="0" data-stage="A"><span>A</span><div><b>規劃</b><small>第一次從這裡開始</small></div></button>
        <button id="tab-B" role="tab" aria-selected="false" aria-controls="stage-panel" tabindex="-1" data-stage="B"><span>B</span><div><b>UI 預覽</b><small>規劃核定後</small></div></button>
        <button id="tab-C" role="tab" aria-selected="false" aria-controls="stage-panel" tabindex="-1" data-stage="C"><span>C</span><div><b>完整網站</b><small>UI 核定後</small></div></button>
      </div>
      <div id="stage-panel" role="tabpanel" aria-labelledby="tab-A" tabindex="0">
        <div class="stage-top"><div><p id="stage-boundary" class="boundary"></p><h3 id="stage-title"></h3><p id="stage-description"></p></div><div class="stage-action"><button class="primary" id="copy-prompt" type="button">複製 A 段完整指令</button><button class="text-button" id="download-prompt" type="button">下載 TXT</button></div></div>
        <div id="a-required-flow" class="required-flow"><strong>A 必須依序完成</strong><ol><li>盤點原件</li><li>grill me 逐題釐清</li><li>使用者明確確認</li><li>整併五項摘要</li><li>團隊核對與送審</li></ol><p>每次一題，等回答再繼續。未確認不能先整併摘要；教材內容仍只採用既有原文。</p></div><div class="review-stop"><b id="stage-stop-title"></b><p id="stage-stop-body"></p></div>
        <details id="prompt-details"><summary>查看完整指令</summary><label class="sr-only" for="prompt-preview">本段完整指令</label><textarea id="prompt-preview" readonly spellcheck="false" rows="16"></textarea><a id="original-prompt-link" href="03_AI指令/A_一鍵規劃.html">閱讀指令說明</a></details>
        <details class="stage-more"><summary>本段要交的檔案與參考文件</summary><div class="work-columns"><section><h4>完成後交付</h4><ul id="stage-deliverables" class="deliverable-list"></ul></section><section><h4>需要時查閱</h4><ul id="stage-reading" class="link-list"></ul></section></div></details>
        <p class="stage-next"><a href="#form-submission-A" data-submission-link>製作團隊：A 摘要核對</a><a href="#submit-A" data-package-link>製作團隊：A 打包送審 →</a></p>
      </div>
      <p id="action-status" class="action-status" role="status" aria-live="polite"></p>
      <noscript><p>請直接開啟 <a href="03_AI指令/A_一鍵規劃.html">A 規劃</a>、<a href="03_AI指令/B_一鍵UI製作.html">B UI</a>、<a href="03_AI指令/C_一鍵完整網站.html">C 完整網站</a>，手動複製指令。</p></noscript>
    </section>

    <section id="setup" data-screen="setup" aria-labelledby="setup-title">
      <p class="eyebrow">只需做一次</p><h1 id="setup-title">首次設定</h1>
      <ol class="simple-steps"><li>解壓縮封裝包，讓 Cowork 可以讀取。</li><li>複製設定指令，貼到 Cowork。</li><li>確認可讀檔後，回到 A 段開始規劃。</li></ol>
      <div class="form-toolbar"><button class="primary" type="button" id="copy-setup">複製首次設定指令</button><button class="secondary" type="button" id="download-setup">下載 TXT</button></div>
      <p class="small">預設直接讀取包內 Skills，無須先安裝。</p>
      <details id="setup-details"><summary>查看設定指令</summary><label class="sr-only" for="setup-preview">首次設定指令</label><textarea id="setup-preview" readonly rows="14" spellcheck="false"></textarea></details>
      <p id="setup-status" class="action-status" role="status" aria-live="polite"></p>
      <p><a href="#workflow">設定完成，開始製作 →</a></p><details><summary>安裝與能力檢查說明</summary><p><a href="04_Skills/安裝與使用.html">Skills 安裝方式</a> · <a href="01_講解與流程/04_Cowork設定與能力檢查.html">Cowork 能力檢查</a></p></details>
    </section>

    <section id="resources" data-screen="resources" aria-labelledby="resources-title">
      <p class="eyebrow">以提供的最新公版為準</p><h1 id="resources-title">範例與素材</h1>
      <p class="lead">最新範例：光的干涉與繞射。先看 02 教案，再對照其他檔案。</p>
      <div class="quick-actions"><a class="download-kit" href="07_範例網頁封包/最新範例.html">開啟最新範例</a><a href="05_共用網站母版/site/preview.html">操作 UI 公版 ↗</a></div>
      <div class="example-files"><h2>範例實際檔名</h2>__EXAMPLE_LINKS__</div>
      <details><summary>流水線對照與原件缺件</summary><p><a href="06_原始公版與範本/最新範例說明.html">核對結果</a> · <a href="06_原始公版與範本/流水線文件對照.csv">文件對照 CSV</a> · <a href="06_原始公版與範本/來源素材對照.csv">素材對照 CSV</a></p><p class="small">原件提及的逐項圖像腳本尚未收錄；可操作素材與缺件分開列示。AI Ready Data 是欄位草案。</p></details>
      <details><summary>共用範本與 Skills</summary><p><a href="05_共用網站母版/site/index.html#downloads">共用素材表與交付範本</a> · <a href="12_教師素材交付包/README.html">教師補件說明</a> · <a href="04_Skills/安裝與使用.html">Skills 使用方式</a></p><ul class="skill-list"><li><span>釐清決策</span><a href="04_Skills/安裝用ZIP/grill-and-plan-zh-tw.zip?v=20261218-roles" download>ZIP</a></li><li><span>教材整合</span><a href="04_Skills/安裝用ZIP/teaching-material-intake.zip?v=20261218-roles" download>ZIP</a></li><li><span>UI 設計</span><a href="04_Skills/安裝用ZIP/teaching-template-ui-designer.zip?v=20261218-roles" download>ZIP</a></li><li><span>網站製作</span><a href="04_Skills/安裝用ZIP/teaching-site-build.zip?v=20261218-roles" download>ZIP</a></li><li><span>實測驗收</span><a href="04_Skills/安裝用ZIP/teaching-site-review.zip?v=20261218-roles" download>ZIP</a></li></ul></details>
      <details><summary>舊版參考</summary><p><a href="07_範例網頁封包/干涉與繞射_原站快照/index.html">十月網站快照</a>只用來觀察整合方式，內容與檔名以本次最新範例為準。</p></details>
    </section>

    <section id="forms" data-screen="forms" aria-labelledby="forms-title">
      <p id="forms-role" class="eyebrow">製作團隊操作</p><h1 id="forms-title">A 摘要核對</h1>
      <div id="a-review">
        <p class="plan-flow">1 匯入 JSON → 2 核對摘要 → 3 下載 JSON</p><p class="small">這是送審前的團隊核對。正式通過或退修由審核者填寫。</p>
        <section class="plan-step"><h2>1. 匯入 A 摘要</h2><label class="fill-field"><span>A階段整合摘要.json</span><input id="import-plan-summary" type="file" accept=".json,application/json"></label><p id="plan-import-status" class="action-status" role="status" aria-live="polite"></p><p id="plan-import-meta" class="small"></p><div class="quick-actions"><button id="clear-plan-summary" type="button" class="text-button" hidden>清除本次摘要</button><button id="undo-plan-clear" type="button" class="text-button" hidden>復原上一步</button></div></section>
        <section id="plan-review-content" class="plan-step" hidden><h2>2. 核對內容</h2><details><summary>grill me 釐清與確認紀錄</summary><pre id="plan-clarification-record"></pre></details><div id="plan-summary-content"></div></section>
        <section id="plan-review-confirm" class="plan-step" hidden><h2>3. 確認並匯出</h2><div class="plan-review-people"><label class="fill-field"><span>團隊核對人</span><input id="plan-reviewer" type="text" autocomplete="name"></label><label class="fill-field"><span>核對日期</span><input id="plan-review-date" type="date"></label></div><label class="confirmation"><input id="plan-reviewed" type="checkbox"><span>我已核對摘要與來源，缺漏已列明。</span></label><button id="export-plan-confirmed" class="primary" type="button" disabled>核對完成，下載送審 JSON</button><p class="small">下載後交回 Cowork，再到<a href="#submit-A">製作團隊：A 打包送審</a>。</p></section>
      </div>
      <div id="package-review" hidden>
        <p>由指定審核者操作；製作團隊交件後等待回覆。</p><p id="package-focus" class="small"></p><p class="plan-flow">1 匯入審核 ZIP → 2 核對成果 ZIP → 3 下載審核回覆</p>
        <section class="plan-step"><h2>1. 匯入審核資料</h2><label class="fill-field"><span>本段的「審核資料.zip」</span><input id="import-package-review" type="file" accept=".zip,application/zip"></label><p class="small">直接選 ZIP，不用解壓縮；資料只在瀏覽器處理。</p><p id="package-status" class="action-status" role="status" aria-live="polite"></p><p id="package-meta" class="small"></p><div class="quick-actions"><button id="clear-package" class="text-button" type="button" hidden>清除本段資料</button><button id="undo-package" class="text-button" type="button" hidden>復原上一步</button></div></section>
        <section id="package-read" class="plan-step" hidden><h2>2. 查看成果與證據</h2><div id="package-documents" class="review-documents"></div><div id="package-evidence" class="review-evidence"></div><label class="fill-field"><span>本次成果 ZIP（核對版本與預覽）</span><input id="package-artifact" type="file" accept=".zip,application/zip"></label><p id="package-artifact-status" class="small" role="status"></p><iframe id="package-artifact-preview" title="本次送審成果預覽" sandbox="allow-scripts" hidden></iframe></section>
        <section id="package-confirm" class="plan-step" hidden><h2>3. 審核者填寫並下載回覆</h2><form id="package-reply-form"><div class="plan-review-people"><label class="fill-field"><span>審核者</span><input id="package-reviewer" required autocomplete="name"></label><label class="fill-field"><span>審核日期</span><input id="package-date" type="date" required></label></div><label class="fill-field"><span>審核結果</span><select id="package-decision"><option value="pending">待審</option><option value="changes_requested">退修</option><option value="approved">通過</option></select></label><label class="fill-field"><span>核定範圍／退修原因</span><textarea id="package-scope" required rows="3"></textarea></label><label class="fill-field"><span>修改意見與待補事項（退修必填）</span><textarea id="package-comments" rows="3"></textarea></label><label id="package-next-label" class="confirmation"><input id="package-next" type="checkbox" disabled><span id="package-next-text">通過後啟動下一段</span></label><button id="export-package-reply" class="primary" type="button">下載審核回覆 JSON</button></form><p class="small">把下載的 JSON 傳回製作團隊，由團隊交回 Cowork。網站不會自動審核或寄送。</p></section>
      </div>
      <noscript><p>摘要匯入需要 JavaScript。</p></noscript>
    </section>

    <section id="delivery" data-screen="delivery" aria-labelledby="delivery-title"><p class="eyebrow">C 完成後</p><h1 id="delivery-title">完整網站交付</h1><p>完整網頁、素材與驗收紀錄整包交給審核者查看，不在本網站另填 C 審核表。</p><ol class="simple-steps"><li>確認完整網站可開啟，附必要素材與實測紀錄。</li><li>將成果包與審核資料一起交給審核者。</li><li>公開上線仍依指定目標與授權處理。</li></ol><p><a href="#review">整包交付指令 →</a></p></section>

    <section id="review" data-screen="review" aria-labelledby="review-title">
      <p class="eyebrow">製作團隊操作</p><h1 id="review-title">打包與送審</h1>
      <div class="review-stage-tabs" aria-label="選擇打包段落"><a href="#submit-A" data-package-stage="A">A 規劃送審</a><a href="#submit-B" data-package-stage="B">B UI 送審</a><a href="#submit-C" data-package-stage="C">C 整包交付</a></div>
      <ol class="simple-steps"><li id="package-prepare">A：先核對摘要，下載 JSON 交回 Cowork。</li><li>複製下方本段指令，交 Cowork 自查並打包；代號與版本自動處理。</li><li id="package-handoff">將成果 ZIP、審核資料 ZIP 與審核入口一起交給審核者。</li></ol>
      <p class="review-stop">本次打包：<strong id="review-stage">A 規劃</strong>。交件後等待審核者回覆，製作團隊不填通過或退修。</p>
      <div class="form-toolbar"><button class="primary" type="button" id="copy-package">複製本段打包送審指令</button></div>
      <p id="review-status" class="action-status" role="status" aria-live="polite"></p>
      <details id="package-details"><summary>查看打包指令</summary><label class="sr-only" for="package-preview">本段打包指令</label><textarea id="package-preview" readonly rows="14"></textarea></details>
      <p class="small">收到回覆後交回 Cowork 校驗。退修留在原段修改；通過後由負責人另啟動下一段。C 直接交整包，發布另行授權。</p>
      <p><a href="13_送審與分離交付/README.html">完整交付說明</a> · <a href="03_AI指令/11_換對話接續.html">換人接續</a></p>
    </section>
    <section id="reviewer" data-screen="reviewer" aria-labelledby="reviewer-title">
      <p class="eyebrow">審核者操作</p><h1 id="reviewer-title">審核收到的成果</h1>
      <p>先選收到的段落。請準備製作團隊交來的兩個 ZIP。</p>
      <div class="review-stage-tabs"><a href="#review-plan">審核 A 規劃</a><a href="#form-submission-B">審核 B UI</a></div>
      <ol class="simple-steps"><li>匯入「審核資料.zip」，閱讀內容與證據。</li><li>匯入配對的「成果 ZIP」，核對實際成果。</li><li>填通過或退修，下載回覆 JSON，傳回製作團隊。</li></ol>
      <p class="small">C 直接查看團隊交付的完整網站、素材與驗收紀錄；本網站不另填 C 審核表。</p>
    </section>
    <footer><a href="團隊操作者手冊.html">操作說明</a> · <a href="README.html">版本內容</a> · <a href="來源與使用說明.html">來源</a></footer>
  </main>
</div>
</body></html>
