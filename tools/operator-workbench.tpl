<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <meta name="description" content="跨科教材網站團隊操作入口：A 規劃、B 公版 UI、C 完整網站，附可填表單、階段指令、Skills、公版、範例與送審工具。"><title>團隊操作工作台｜跨科教材網站製作封裝包</title>
  <link rel="stylesheet" href="tools/operator.css">
  <script id="operator-data" type="application/json">__OPERATOR_DATA__</script>
  <script src="tools/operator.js" defer></script>
  <script id="forms-data" type="application/json">__FORMS_DATA__</script>
  <script src="tools/forms.js" defer></script>
</head>
<body>
<a class="skip" href="#main">跳至操作內容</a>
<header class="topbar"><a class="brand" href="開始使用.html">教材網站製作封裝包</a><span>團隊操作入口 · v1.4.0</span><a class="library-link" href="文件總覽.html">完整文件目錄</a></header>
<div class="workbench">
  <aside class="rail" aria-label="工作台導覽">
    <div class="rail-title">從這一頁開始</div>
    <nav><a href="#start">01　準備與操作</a><a href="#setup">首次設定與 Skills</a><a href="#workflow">02　三段執行指令</a><a href="#review">03　驗收與送審</a><a href="#forms">04　直接填寫表單</a><a href="#resources">05　素材與 Skills</a></nav>
    <div class="rail-note"><strong>同一個專案，逐段交付。</strong><p>規劃通過才做 UI；UI 通過才做全站。每段完成停下，下一段由負責人明確啟動。</p><a href="團隊操作者手冊.html">閱讀操作者手冊</a></div>
    <a href="08_流程與架構圖/圖表總覽.html">查看流程與架構圖</a>
  </aside>
  <main id="main" tabindex="-1">
    <section class="intro" id="start" aria-labelledby="intro-title">
      <h1 id="intro-title">團隊操作工作台</h1>
      <p class="lead">讀懂本段工作，複製指令交給 Cowork，完成後帶著成果送審。</p>
      <div class="online-download"><strong>線上看流程，下載整包交給 Cowork</strong><p>本頁可閱讀、複製指令與填表。實際製作前，請下載完整封包並解壓縮，讓 Cowork 讀取其中的 Skills、公版、範例與工具。</p><a class="download-kit" href="https://changyi123456.github.io/teaching-site-team-kit/downloads/teaching-site-kit-v1.4.0.zip" download>下載完整封裝包 v1.4.0（約 48 MB）</a><p class="small">若已下載並解壓縮，可直接使用下方指令。表單只暫存在目前瀏覽器；填完請匯出，再放入專案或傳給審核者。</p></div>
      <ol class="start-steps"><li><b>準備</b><span>解壓縮整包，讓 Cowork 能讀取封裝包、教材及專案資料夾。</span></li><li><b>執行</b><span>初次先做 Skills 設定；再選 A／B／C，複製指令貼到 Cowork。</span></li><li><b>送審</b><span>核對本段交付物，填送審摘要與必要驗收紀錄，交給審核者。</span></li></ol>
      <div class="reading-line"><span>首次必讀</span><a href="團隊操作者手冊.html">操作者手冊</a><a href="01_講解與流程/04_Cowork設定與能力檢查.html">Cowork 能力與設定</a><a href="04_Skills/安裝與使用.html">Skills 安裝方式</a></div>
      <details class="project-settings"><summary>先填一次資料夾位置，三段指令共用</summary><div class="settings-fields">
        <label>封裝包位置<input id="kit-path" type="text" autocomplete="off" placeholder="例如：你解壓縮的封裝包資料夾"></label>
        <label>教師教材資料位置<input id="materials-path" type="text" autocomplete="off" placeholder="既有公版、正文與實際素材所在位置"></label>
        <label>專案位置<input id="project-path" type="text" autocomplete="off" placeholder="A 段新建；B、C 沿用同一專案"></label>
      </div><p class="small">位置留白時，指令保留待填標記。只填資料夾位置，不會讀取其內容；離開或重新整理本頁後不保存。</p></details>
    </section>

    <section id="setup" aria-labelledby="setup-title">
      <div class="section-heading"><h2 id="setup-title">第一次使用：先讓 Skills 就緒</h2><a href="04_Skills/安裝與使用.html">安裝與直接讀取說明</a></div>
      <p>同事不必預先擁有這五個 skills。先讓 Cowork 讀取整份封裝包，再貼首次設定指令：確認檔案與能力，採用包內文件規則，完成後停下。</p>
      <div class="form-toolbar"><button class="primary" type="button" id="copy-setup">複製首次設定指令</button><button class="secondary" type="button" id="download-setup">下載首次設定 TXT</button></div>
      <details id="setup-details"><summary>檢視／手動複製首次設定指令</summary><label class="sr-only" for="setup-preview">首次設定指令</label><textarea id="setup-preview" readonly rows="14" spellcheck="false"></textarea></details>
      <p id="setup-status" class="action-status" role="status" aria-live="polite"></p>
      <p class="small">預設直接讀取；正式安裝可另選。帳號安裝可能需要手動上傳 ZIP，不能保證一個 prompt 就能替你完成。此按鈕只複製文字，不會安裝或啟動 AI。</p>
      <a href="03_AI指令/0_首次設定與Skills就緒.html">完整步驟與安裝選項</a>
    </section>

    <section id="workflow" aria-labelledby="workflow-title">
      <div class="section-heading"><h2 id="workflow-title">這次要執行哪一段？</h2><a href="一鍵啟動指令.html">三段規則</a></div>
      <p>第一次選 A。B 與 C 先核對前一段的審核原文和版本；切換此頁籤不會核定專案。</p>
      <div class="stage-tabs" role="tablist" aria-label="選擇本次工作段落">
        <button id="tab-A" role="tab" aria-selected="true" aria-controls="stage-panel" tabindex="0" data-stage="A"><span>A</span><div><b>規劃</b><small>先決定教什麼、怎麼教</small></div></button>
        <button id="tab-B" role="tab" aria-selected="false" aria-controls="stage-panel" tabindex="-1" data-stage="B"><span>B</span><div><b>UI</b><small>套公版，確認版面與操作</small></div></button>
        <button id="tab-C" role="tab" aria-selected="false" aria-controls="stage-panel" tabindex="-1" data-stage="C"><span>C</span><div><b>完整網站</b><small>補齊內容、功能並實測</small></div></button>
      </div>
      <div id="stage-panel" role="tabpanel" aria-labelledby="tab-A" tabindex="0">
        <div class="stage-top"><div><p id="stage-boundary" class="boundary"></p><h3 id="stage-title"></h3><p id="stage-description"></p></div><div class="stage-action"><button class="primary" id="copy-prompt" type="button">複製 A 段完整指令</button><button class="text-button" id="download-prompt" type="button">下載這段指令 TXT</button></div></div>
        <p class="execution-note">此按鈕會複製指令；請貼到 Cowork 才會執行。本頁不會啟動 AI、修改專案或上傳檔案。</p>
        <div class="work-columns"><section><h4>開始前先讀</h4><ul id="stage-reading" class="link-list"></ul></section><section><h4>完成後要交什麼</h4><ul id="stage-deliverables" class="deliverable-list"></ul></section></div>
        <div class="review-stop"><b id="stage-stop-title"></b><p id="stage-stop-body"></p></div>
        <details id="prompt-details"><summary>檢視完整指令／手動複製</summary><label class="sr-only" for="prompt-preview">本段完整指令</label><textarea id="prompt-preview" readonly spellcheck="false" rows="16"></textarea><a id="original-prompt-link" href="03_AI指令/A_一鍵規劃.html">閱讀原始指令與說明</a></details>
        <p class="reading-line"><a href="#form-book">填 R01–R10</a><a href="#form-acceptance">填驗收結果</a><a href="#form-submission">填本段送審摘要</a></p><div class="submit-row"><div><b>這一段完成後</b><p>整理成果版本、待補與證據，交給審核者。不要代填「通過」。</p></div><button class="secondary" id="copy-submission" type="button">複製 A 段送審摘要格式</button></div>
        <p><a href="13_送審與分離交付/README.html">檔案傳遞與兩包交付說明</a></p><button class="primary" type="button" id="copy-package">複製本段打包送審指令</button><p class="small">先把填寫的表單匯出存入專案 review，再貼指令給 Cowork，產生成果 ZIP 與審核 ZIP。</p><details id="package-details"><summary>檢視打包送審指令</summary><label class="sr-only" for="package-preview">本段打包送審指令</label><textarea id="package-preview" readonly rows="14"></textarea></details><details id="submission-details"><summary>檢視送審摘要格式</summary><label class="sr-only" for="submission-preview">送審摘要格式</label><textarea id="submission-preview" readonly spellcheck="false" rows="10"></textarea></details>
      </div>
      <p id="action-status" class="action-status" role="status" aria-live="polite"></p>
      <noscript><p class="warning">瀏覽器未啟用 JavaScript，請直接開啟 <a href="03_AI指令/A_一鍵規劃.html">A 規劃</a>、<a href="03_AI指令/B_一鍵UI製作.html">B UI</a>、<a href="03_AI指令/C_一鍵完整網站.html">C 完整網站</a>，選取指令手動複製。</p></noscript>
    </section>

    <section id="review" aria-labelledby="review-title">
      <div class="section-heading"><h2 id="review-title">驗收表由誰填？送審要準備什麼？</h2></div>
      <p><strong>製作者先自查、填表與附證據；審核者再看成果並決定。</strong>AI 可以協助實測與整理紀錄，製作者仍要核對；尚未做過的測試不能填通過。</p>
      <div class="table-scroll"><table><thead><tr><th>角色</th><th>負責什麼</th><th>使用文件</th></tr></thead><tbody>
        <tr><th scope="row">團隊操作者／開發者</th><td>核對交付物，實測 UI 與功能，填驗收結果、版本與證據，整理送審摘要。</td><td><a href="02_審核與清單/製作者checklist.html">製作者 checklist</a><br><a href="02_審核與清單/一致性與功能驗收表.html">一致性與功能驗收表</a><br><a href="02_審核與清單/製作者送審摘要.html">送審摘要</a></td></tr>
        <tr><th scope="row">教師／學科確認者</th><td>核對正文、目標、題目、答案與評量規準；補足內容或素材缺口。無須代填技術測試。</td><td><a href="02_審核與清單/教學網站規劃與審核書.html">審核書 R02、R03、R05、R07</a><br><a href="12_教師素材交付包/README.html">教師補件說明</a></td></tr>
        <tr><th scope="row">審核者／專案負責人</th><td>查看指定版本的成果與驗收證據，回覆通過或退修；決定是否啟動下一段及發布。</td><td><a href="02_審核與清單/教學網站規劃與審核書.html">同一份 R01–R10</a><br><a href="13_送審與分離交付/README.html">收到審核包後，開「開始審查.html」填回覆</a></td></tr>
      </tbody></table></div>
      <p class="small">同一人可以兼任不同角色，但自查與核定要分開記錄。A 只審規劃；B 驗預覽並註明範圍；C 才驗完整網站。上述表單連結會開啟可填版本。填完匯出 Markdown，再放入你的專案 review 資料夾。</p>
      <div class="handoff-strip"><h3>每次送審，帶齊這四件</h3><ol><li>本段成果入口與版本</li><li>同一份 R01–R10 審核書</li><li>本段需要的自查／驗收證據</li><li>待補、限制與要審核者決定的事項</li></ol><a href="02_審核與清單/製作者送審摘要.html">開啟可填的送審格式</a></div>
    </section>

    <section id="forms" aria-labelledby="forms-title">
      <div class="section-heading"><h2 id="forms-title">直接填寫與匯出</h2><a href="團隊操作者手冊.html">填表與交接說明</a></div>
      <p>選一份表單直接填寫。正式送審的審核者請使用收到的審核包內「開始審查.html」回覆，以綁定版本。草稿暫存在目前瀏覽器；交接或更換專案前，請下載 JSON 備份。匯出的 Markdown 放入專案 <code>review/</code>，交給相應負責人確認。</p>
      <p class="small">每個瀏覽器儲存空間只保留一組五份表單。換瀏覽器、搬動資料夾或清除瀏覽資料可能無法找回草稿；JSON 備份可還原。此頁不會上傳資料、辨識審核者身分或修改專案狀態。</p>
      <label class="fill-field form-choice"><span>選擇要填的表單</span><select id="form-picker"></select></label>
      <div class="form-toolbar"><button class="primary" id="export-form" type="button">匯出這份表單 Markdown</button><button class="secondary" id="save-forms" type="button">暫存草稿</button><button class="secondary" id="backup-forms" type="button">下載全部表單 JSON 備份</button></div>
      <details class="backup-options"><summary>還原備份／開始新專案</summary><label class="fill-field"><span>選擇此工作台匯出的 JSON 備份（將詢問是否取代草稿）</span><input id="import-forms" type="file" accept=".json,application/json"></label><button class="text-button" id="new-forms" type="button">建立空白草稿</button></details>
      <p id="form-status" class="action-status" role="status" aria-live="polite"></p>
      <h3 id="form-document-title"></h3><p id="form-role" class="review-stop"></p>
      <div id="form-fields"></div>
      <noscript><p>填寫功能需要啟用 JavaScript；也可用文字編輯器填寫 <a href="02_審核與清單/一致性與功能驗收表.md">Markdown 驗收表</a>。</p></noscript>
    </section>

    <section id="resources" aria-labelledby="resources-title">
      <div class="section-heading"><h2 id="resources-title">常用資料，一處取得</h2><a href="13_送審與分離交付/README.html">檔案式送審與網站分離</a></div>
      <div class="resource-grid">
        <section><h3>公版與素材</h3><ul class="link-list"><li><a href="05_共用網站母版/site/preview.html">操作正式 UI 公版</a><span>查看三區、主題與翻頁；預留功能不等於已實作。</span></li><li><a href="05_共用網站母版/site/index.html#downloads">正式素材表與交付 ZIP</a><span>Word、CSV、互動需求與資料夾範本。</span></li><li><a href="01_講解與流程/03_公版對照與資料缺口.html">原有教師公版怎麼用</a><span>先整合已有資料，只補缺口。</span></li><li><a href="07_範例網頁封包/干涉與繞射_原站快照/index.html">查看原網站整合範例</a><span>參考內容整合；新課程的 UI 沿用正式公版。</span></li></ul></section>
        <section><h3>五個 Skills</h3><p class="small">先看 <a href="04_Skills/安裝與使用.html">安裝說明</a>；沒有安裝入口時，可讓 AI 直接讀取 skill 文件。</p><ul class="skill-list"><li><span>grill me · 釐清決策</span><a href="04_Skills/安裝用ZIP/grill-and-plan-zh-tw.zip" download>ZIP</a></li><li><span>intake · 教材整合</span><a href="04_Skills/安裝用ZIP/teaching-material-intake.zip" download>ZIP</a></li><li><span>UI 設計師 · 套版</span><a href="04_Skills/安裝用ZIP/teaching-template-ui-designer.zip" download>ZIP</a></li><li><span>build · 網站製作</span><a href="04_Skills/安裝用ZIP/teaching-site-build.zip" download>ZIP</a></li><li><span>review · 實測驗收</span><a href="04_Skills/安裝用ZIP/teaching-site-review.zip" download>ZIP</a></li></ul></section>
      </div>
      <div class="reading-line"><span>接手與後續</span><a href="03_AI指令/11_換對話接續.html">同一段換人接續</a><a href="01_講解與流程/11_一鍵工作流程與共同開發.html">版本與狀態規則</a><a href="03_AI指令/09_發布與線上複驗.html">成品核定後發布</a><a href="11_驗證與交付/驗證紀錄.html">封裝包驗證與限制</a></div>
    </section>
    <footer><p>本頁可隨封裝包離線使用。協作時交付整份封裝包，請團隊開啟「開始使用.html」。</p><a href="README.html">版本與封裝內容</a> · <a href="來源與使用說明.html">來源與使用說明</a></footer>
  </main>
</div>
</body></html>
