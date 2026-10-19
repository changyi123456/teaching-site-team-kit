window.TemplateData = {
  "domains": [
    "自然",
    "數學",
    "英文",
    "國文",
    "資訊科技",
    "藝術"
  ],
  "themes": [
    {
      "id": "forest",
      "name": "原版墨綠",
      "board": "#142019",
      "paper": "#F7F3E9",
      "accent": "#F0C96F"
    },
    {
      "id": "blue",
      "name": "靛藍紙白",
      "board": "#20344D",
      "paper": "#F7F9FC",
      "accent": "#BED6F2"
    },
    {
      "id": "clay",
      "name": "暖白赭紅",
      "board": "#573A35",
      "paper": "#FCF7F0",
      "accent": "#F0C6A4"
    },
    {
      "id": "teal",
      "name": "石墨青綠",
      "board": "#263B3C",
      "paper": "#F3F8F6",
      "accent": "#ACE0CE"
    }
  ],
  "specs": [
    {
      "id": "TXT",
      "name": "課文與表格",
      "icon": "align-left",
      "format": "DOCX · TXT · MD",
      "provide": "可編輯課文、標題層級、素材插入位置；公式請保留可編輯來源。",
      "tip": "以 [插入 U01-S01-IMG001] 指定位置，不必自行排成網頁。"
    },
    {
      "id": "IMG",
      "name": "圖片與圖說",
      "icon": "image",
      "format": "PNG · JPG · SVG",
      "provide": "原圖、圖題、替代文字、出處與授權。",
      "tip": "建議長邊至少 1600 px；不足時交原檔即可，無須放大。SVG 另附 PNG 預覽。"
    },
    {
      "id": "AUD",
      "name": "音訊與聽力",
      "icon": "headphones",
      "format": "MP3 · WAV",
      "provide": "音檔、逐字稿、語言與說話者角色；分段播放請附時間標記。",
      "tip": "MP3 作網頁播放版，WAV 可作原始檔；不自動播放。"
    },
    {
      "id": "SPK",
      "name": "口說與錄音",
      "icon": "mic",
      "format": "DOCX · 示範音檔（選填）",
      "provide": "口說題目、操作說明、錄音時間與回饋需求；示範音檔為選填。",
      "tip": "播放、錄音、語音辨識、發音評分及 AI 回饋分開勾選；需求確認後另行整合。"
    },
    {
      "id": "VID",
      "name": "影片與字幕",
      "icon": "film",
      "format": "MP4 · VTT · SRT",
      "provide": "影片原檔或合法嵌入網址、字幕、文字摘要、出處與授權。",
      "tip": "建議 1080p；MP4 播放版建議 H.264 視訊與 AAC 音訊。私有網址須提供可供製作團隊存取的方式。"
    },
    {
      "id": "WEB",
      "name": "互動網頁",
      "icon": "mouse-pointer-2",
      "format": "ZIP · 網址 · 需求 DOCX",
      "provide": "已有成品：完整網頁套件或網址。委託開發：填寫目的、操作、輸入、輸出與回饋。",
      "tip": "ZIP 入口 index.html，使用相對路徑。須適應可用寬高，操作與內容採左右分頁，不得向下捲動；附依賴及裝置需求，不放金鑰。"
    },
    {
      "id": "QST",
      "name": "練習與回饋",
      "icon": "list-checks",
      "format": "DOCX",
      "provide": "題型、題幹、選項、答案、解析；開放題附評量規準。",
      "tip": "逐題指定 ID 與對應小節；說明是否允許重試、何時顯示解析。"
    },
    {
      "id": "ATT",
      "name": "教師資源與附件",
      "icon": "files",
      "format": "PDF ＋ 可編輯原檔",
      "provide": "學習單、投影內容、教師指引或無設備活動；註明對象、用途與對應小節。",
      "tip": "按教學需要選用，不要求所有領域都製作全套。"
    }
  ],
  "downloads": [
    {
      "file": "教材素材填寫模板.docx",
      "name": "教材素材填寫模板",
      "ext": "DOCX",
      "desc": "填入單元、小節、課文與素材位置。"
    },
    {
      "file": "互動元件需求模板.docx",
      "name": "互動元件需求模板",
      "ext": "DOCX",
      "desc": "已有成品或委託開發，使用同一份需求表。"
    },
    {
      "file": "素材清單.csv",
      "name": "素材清單",
      "ext": "CSV",
      "desc": "彙整素材編號、檔名、用途及授權。"
    },
    {
      "file": "交付資料夾範本.zip",
      "name": "完整素材交付包",
      "ext": "ZIP",
      "desc": "含兩份 Word、清單、分類資料夾與檢查表。"
    }
  ],
  "csvFields": [
    "素材 ID",
    "單元 ID",
    "小節 ID",
    "插入位置",
    "類型",
    "檔名",
    "圖題或說明",
    "替代文字或逐字稿檔名",
    "出處",
    "授權",
    "版本",
    "備註"
  ],
  "domainHints": {
    "自然": "可選用模擬操作、觀察紀錄與圖表。",
    "數學": "可選用公式、幾何操作與解題步驟。",
    "英文": "可選用聽力、口說、逐字稿與閱讀練習。",
    "國文": "可選用篇章閱讀、朗讀、注釋與口語表達。",
    "資訊科技": "可選用程式碼、操作步驟與互動網頁。",
    "藝術": "可選用作品比較、音樂欣賞與創作歷程。"
  }
};
