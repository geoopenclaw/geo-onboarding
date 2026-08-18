# GEO Client Onboarding 部署指南

## 📋 概述

呢個項目係 GEO Securities 客戶登記系統，包括：
- 客戶登記表單網站
- Google Sheets 數據儲存
- Katrina AI 助手自動檢測同創建 sub-agent

## 🚀 部署步驟

### Step 1: 設置 Google Sheets

1. **創建 Google Sheet**
   - 打開 https://sheet.new
   - 將工作表改名為 `客戶登記`
   - 添加標題行：
     | 時間 | 姓名 | 電話 | 地址 | 有電腦 | 電腦類型 | 同意 |

2. **創建 Google Apps Script**
   - 去 https://script.google.com/
   - 點擊 "New Project"
   - 將 `GoogleAppsScript.js` 內容貼上
   - 點擊 "Deploy" > "New deployment"
   - 選擇 "Web app"
   - 設定：
     - Description: GEO Client Onboarding
     - Execute as: Me
     - Who has access: Anyone
   - 點擊 "Deploy"
   - 複製 Web App URL

### Step 2: 更新 HTML 配置

1. 編輯 `index.html`
2. 搵到呢行：
   ```javascript
   const GOOGLE_SCRIPT_URL = 'YOUR_GOOGLE_APPS_SCRIPT_URL_HERE';
   ```
3. 將 `'YOUR_GOOGLE_APPS_SCRIPT_URL_HERE'` 替換為你既 Web App URL

### Step 3: 部署到 GitHub Pages

```bash
cd ~/.openclaw/workspace/client-onboarding
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/geo-onboarding.git
git push -u origin main
```

然後喺 GitHub Settings > Pages 度設置：
- Source: Deploy from a branch
- Branch: main / (root)

### Step 4: 配置 Katrina (OpenClaw)

 Katrina 會每 3 分鐘檢查 Google Sheet：
- 读取 `config.json` 中既 `google_sheet_csv_url`
- 檢查新既登記記錄
- 自動創建 sub-agent 同發送 welcome message

## 🔧 配置選項

### config.json 說明

```json
{
  "google_sheet_csv_url": "YOUR_GOOGLE_SHEET_CSV_URL",
  "last_checked_row": 2,
  "whatsapp_template": {
    "welcome_message": "Hi {name}! ...",
    "user_guide": "📖 GEO AI 助手用戶指南 ..."
  }
}
```

### 獲取 Google Sheet CSV URL

1. 打開你既 Google Sheet
2. 點擊 File > Share > Publish to web
3. 選擇 "Comma-separated values (.csv)"
4. 點擊 "Publish"
5. 複製顯示既 URL
6. 將 `edit#gid=0` 改為 `pub?output=csv`

## 📱 功能

### 客戶登記表單
- 姓名 (必填)
- 電話號碼 (必填) - Katrina 會用呢個創建 sub-agent
- 地址 (必填)
- 是否有電腦 (必填)
- 電腦類型 (如果選 "有")
- 同意條款 (必填)

### Katrina 自動處理

當有新客戶登記時：
1. Katrina 檢測到新既 CSV row
2. 創建 sub-agent (phone-{號碼}-agent)
3. 發送 welcome message 去客戶既 WhatsApp
4. 發送用戶指南
5. 詢問偏好既 News Brief 同 Stock Summary 時間
6. 設置每日定時派送

## 🐛 故障排除

### 表單提交失敗
- 確認 Google Apps Script 已正確部署
- 確認 URL 已正確填入 index.html
- 檢查瀏覽器 Console 既錯誤信息

### Katrina 檢測不到新客戶
- 確認 config.json 中既 CSV URL 正確
- 確認 last_checked_row 設置正確
- 運行 `python process_registrations.py` 手動測試

## 📝 文件結構

```
client-onboarding/
├── index.html              # 客戶登記表單
├── GoogleAppsScript.js     # Google Apps Script 代碼
├── config.json            # Katrina 配置
├── process_registrations.py # 處理登記腳本
├── server.py              # 本地服務器（可選）
└── README.md              # 本文件
```
