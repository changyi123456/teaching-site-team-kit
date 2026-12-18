<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="團隊教材網站製作：準備教材、選擇 A 規劃／B UI／C 完整網站，再複製指令。"><title>團隊工作台｜教材網站製作</title>
  <link rel="icon" href="tools/team-icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="tools/operator.css?v=1.7.3">
  <script id="operator-data" type="application/json">__OPERATOR_DATA__</script>
  <script id="forms-data" type="application/json">__FORMS_DATA__</script>
  <script src="tools/operator.js?v=1.7.3" defer></script><script src="tools/plan-clarification.js?v=1.7.3" defer></script><script src="tools/forms.js?v=1.7.3" defer></script>
</head>
<body>
<a class="skip" href="#main">跳至操作內容</a>
<header class="topbar"><a class="brand" href="#workflow">教材網站・團隊工作台</a><span>v1.7.3 · 範例更新 2026.12.11</span><a class="library-link" href="文件總覽.html">完整文件</a></header>
<div class="workbench">
  <aside class="rail" aria-label="工作台導覽">
    <div class="rail-title">這次要做什麼？</div>
    <nav><a href="#workflow" data-view="work">開始製作</a><a href="#setup" data-view="setup">首次設定</a><a href="#resources" data-view="resources">最新範例與素材</a><a href="#forms" data-view="forms">填寫與匯出表單</a><a href="#review" data-view="review">送審與交接</a></nav>
    <div class="rail-note"><strong>A → 審核 → B → 審核 → C</strong><p>每次只做一段。完成送審，核定後再啟動下一段；發布另行授權。</p><a href="團隊操作者手冊.html">操作說明</a></div>
  </aside>
  <main id="main" tabindex="-1"><aside id="content-use-rule" class="content-use-rule"><strong>教材呈現與網站製作限制</strong><p>後續教材呈現與網站製作，僅得依現有內容整併、編排與呈現；所有用字、用詞、語句與內容，不得擅自創作、新增、改寫、換詞或補寫。</p><a href="00_內容使用與網站製作限制.txt">適用範圍與缺漏處理</a></aside>
    <section class="intro" id="start" data-screen="work" aria-labelledby="intro-title">
      <p class="eyebrow">把教材做成網站，從這裡開始</p><h1 id="intro-title">選一段，複製指令。</h1>
      <p class="lead">先下載並解壓縮，讓 Cowork 讀取封裝包與教材。</p>
      <div class="quick-actions"><a class="download-kit" id="kit-download" href="downloads/teaching-site-kit-v1.7.3.zip" download>下載最新工作包</a><a href="#resources">看最新教學範例 ↗</a></div>
      <p class="small">第一次使用，先完成<a href="#setup">首次設定</a>；已設定可直接選下方段落。</p>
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
        <p class="stage-next"><a href="#form-submission-A" data-submission-link>核對五項整合摘要</a><a href="#review">打包與送審 →</a></p>
      </div>
      <p id="action-status" class="action-status" role="status" aria-live="polite"></p>
      <noscript><p>請直接開啟 <a href="03_AI指令/A_一鍵規劃.html">A 規劃</a>、<a href="03_AI指令/B_一鍵UI製作.html">B UI</a>、<a href="03_AI指令/C_一鍵完整網站.html">C 完整網站</a>，手動複製指令。</p></noscript>
    </section>

    <section id="setup" data-screen="setup" aria-labelledby="setup-title">
      <p class="eyebrow">只需做一次</p><h1 id="setup-title">首次設定</h1>
      <ol class="simple-steps"><li>解壓縮封裝包，讓 Cowork 可以讀取。</li><li>複製設定指令，貼到 Cowork。</li><li>確認可讀檔後，回到 A 段開始規劃。</li></ol>
      <div id="general-form-actions" class="form-toolbar"><button class="primary" type="button" id="copy-setup">複製首次設定指令</button><button class="secondary" type="button" id="download-setup">下載 TXT</button></div>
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
      <details><summary>共用範本與 Skills</summary><p><a href="05_共用網站母版/site/index.html#downloads">共用素材表與交付範本</a> · <a href="12_教師素材交付包/README.html">教師補件說明</a> · <a href="04_Skills/安裝與使用.html">Skills 使用方式</a></p><ul class="skill-list"><li><span>釐清決策</span><a href="04_Skills/安裝用ZIP/grill-and-plan-zh-tw.zip?v=1.7.3" download>ZIP</a></li><li><span>教材整合</span><a href="04_Skills/安裝用ZIP/teaching-material-intake.zip?v=1.7.3" download>ZIP</a></li><li><span>UI 設計</span><a href="04_Skills/安裝用ZIP/teaching-template-ui-designer.zip?v=1.7.3" download>ZIP</a></li><li><span>網站製作</span><a href="04_Skills/安裝用ZIP/teaching-site-build.zip?v=1.7.3" download>ZIP</a></li><li><span>實測驗收</span><a href="04_Skills/安裝用ZIP/teaching-site-review.zip?v=1.7.3" download>ZIP</a></li></ul></details>
      <details><summary>舊版參考</summary><p><a href="07_範例網頁封包/干涉與繞射_原站快照/index.html">十月網站快照</a>只用來觀察整合方式，內容與檔名以本次最新範例為準。</p></details>
    </section>

    <section id="forms" data-screen="forms" aria-labelledby="forms-title">
      <p class="eyebrow">製作者填寫，審核者決定</p><h1 id="forms-title">填寫與匯出</h1>
      <p id="form-instructions">選表單填寫，匯出 Markdown 放入專案 review/。</p>
      <div id="plan-summary-tools" class="plan-intake" hidden><strong>匯入摘要 → 核對內容 → 下載送審 JSON</strong><label class="fill-field"><span>選擇 Cowork 產生的 A階段整合摘要.json</span><input id="import-plan-summary" type="file" accept=".json,application/json"></label><p id="plan-import-status" class="action-status" role="status" aria-live="polite"></p><p id="plan-import-meta" class="small"></p><p id="plan-draft-issues" class="small"></p><div class="quick-actions"><button id="clear-plan-summary" class="secondary" type="button">清除目前 A 摘要</button><button id="undo-plan-clear" class="secondary" type="button" hidden>復原剛才清除</button><button id="plan-export-draft" class="secondary" type="button">下載 A 摘要草稿 JSON</button></div><p class="small">缺資料可先保留草稿；正式送審前需補齊確認資料並完成團隊核對。</p></div>
      <label id="form-choice" class="fill-field form-choice"><span>選擇表單</span><select id="form-picker"></select></label>
      <div id="general-form-actions" class="form-toolbar"><button class="primary" id="export-form" type="button">匯出這份表單 Markdown</button><button class="secondary" id="save-forms" type="button">暫存草稿</button><button class="secondary" id="backup-forms" type="button">備份全部表單（非 A 摘要）</button></div>
      <details id="general-backup-options" class="backup-options"><summary>還原全部表單備份／建立空白草稿</summary><label class="fill-field"><span>選擇全部表單備份（非 A階段整合摘要.json）</span><input id="import-forms" type="file" accept=".json,application/json"></label><button class="text-button" id="new-forms" type="button">建立空白草稿</button><p class="small">每個瀏覽器保留一組草稿；交接或換專案前請先備份。正式審核回覆使用審核包內「開始審查.html」。</p></details>
      <p id="form-status" class="action-status" role="status" aria-live="polite"></p>
      <h2 id="form-document-title"></h2><p id="form-role" class="review-stop"></p><details id="plan-clarification" class="plan-intake" hidden><summary id="plan-clarification-title">grill me 釐清確認紀錄</summary><pre id="plan-clarification-record"></pre></details><div id="form-fields"></div>
      <noscript><p>填寫功能需要 JavaScript；也可直接填寫<a href="02_審核與清單/一致性與功能驗收表.md">原始表單</a>。</p></noscript>
    </section>

    <section id="review" data-screen="review" aria-labelledby="review-title">
      <p class="eyebrow">每一段完成後</p><h1 id="review-title">打包、送審、等回覆</h1>
      <ol class="simple-steps"><li>A 先完成 grill me 逐題釐清與使用者確認，再<a href="#form-submission-A" data-submission-link>核對五項整合摘要</a>；B、C 填送審摘要並附<a href="#form-acceptance">驗收結果</a>。</li><li>A 將核對後的 JSON 交回 Cowork；B、C 匯出表單到 review/，再複製本段打包指令。</li><li>交付「成果 ZIP＋審核 ZIP」。審核者開啟「開始審查.html」回覆。</li></ol>
      <p class="review-stop">目前選擇：<strong id="review-stage">A 規劃</strong>。請先在<a href="#workflow">開始製作</a>確認本次段落。</p>
      <div id="general-form-actions" class="form-toolbar"><button class="primary" type="button" id="copy-package">複製本段打包送審指令</button><button class="secondary" id="copy-submission" type="button">複製送審摘要格式</button></div>
      <p id="review-status" class="action-status" role="status" aria-live="polite"></p>
      <details id="package-details"><summary>查看打包指令</summary><label class="sr-only" for="package-preview">本段打包指令</label><textarea id="package-preview" readonly rows="14"></textarea></details>
      <details id="submission-details"><summary>查看送審摘要格式</summary><label class="sr-only" for="submission-preview">送審摘要格式</label><textarea id="submission-preview" readonly rows="10"></textarea></details>
      <details><summary>角色與核對重點</summary><ul><li>製作者：自查、實測、填表與附證據；未測如實寫。</li><li>教師：核對教材、題目、答案與來源。</li><li>審核者：核對版本並回覆通過或退修。</li></ul><p>每段完成停下，核定後再由負責人啟動下一段。C 驗收完成後，發布另行授權。</p></details>
      <p><a href="13_送審與分離交付/README.html">完整交付說明</a> · <a href="03_AI指令/11_換對話接續.html">換人接續</a></p>
    </section>
    <footer><a href="團隊操作者手冊.html">操作說明</a> · <a href="README.html">版本內容</a> · <a href="來源與使用說明.html">來源</a></footer>
  </main>
</div>
</body></html>
