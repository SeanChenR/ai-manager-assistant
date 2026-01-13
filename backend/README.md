# Backend - AI Manager Assistant

基於 Google Agent Development Kit (ADK) 和 Agent2Agent (A2A) Protocol 建構的郵件與行事曆管理 Agent。

## 專案結構

```
backend/
├── app/                      # 核心應用程式碼
│   ├── agent.py              # Agent 主要邏輯
│   ├── agent_executor.py     # Agent 執行器
│   ├── prompt_builder.py     # Prompt 建構器和 A2UI 模板
│   └── tools/                # 工具模組
│       ├── email_tool.py     # Gmail 整合
│       └── calendar_tool.py  # Google Calendar 整合
├── utils/                    # 工具程式
│   └── get_refresh_token.py  # OAuth Refresh Token 取得工具
├── .env                      # 環境變數設定（需自行建立）
├── Makefile                  # 常用指令
└── pyproject.toml            # 專案依賴與設定
```

## 環境需求

開始之前，請確保已安裝：
- **uv**: Python 套件管理工具 - [安裝說明](https://docs.astral.sh/uv/getting-started/installation/)
- **Google Cloud SDK**: 用於 GCP 服務 - [安裝說明](https://cloud.google.com/sdk/docs/install)
- **Python 3.13+**: 專案使用的 Python 版本

## 快速開始

### 1. 安裝依賴

```bash
cd backend
uv sync
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

### 2. 設定環境變數

在 `/backend/.env` 建立檔案：

```bash
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your_project_id
GOOGLE_CLOUD_LOCATION=global
GOOGLE_GENAI_USE_VERTEXAI=True
GEMINI_MODEL=gemini-3-flash-preview

# Google OAuth Credentials for Gmail and Calendar
GOOGLE_CLIENT_ID=your_client_id
GOOGLE_CLIENT_SECRET=your_client_secret
GOOGLE_REFRESH_TOKEN=your_refresh_token
```

### 3. 取得 Google Refresh Token

執行以下指令以取得 OAuth Refresh Token：

```bash
cd backend
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python ./utils/get_refresh_token.py

# 或使用
uv run python ./utils/get_refresh_token.py
```

> 執行後會開啟瀏覽器進行 Google OAuth 授權，授權完成後會在終端顯示 refresh token。將取得的 token 填入 `.env` 檔案的 `GOOGLE_REFRESH_TOKEN` 欄位。

### 4. 啟動 Agent

```bash
make a2a
```

- A2A server：`http://localhost:10003`
- Agent Card：`http://localhost:10003/.well-known/agent-card.json`

## 常用指令

| 指令 | 說明 |
|------|------|
| `make install` | 安裝所有必要的依賴套件 |
| `make a2a` | 啟動 A2A Agent 伺服器 |
| `make playground` | 啟動本地開發環境測試 Agent |
| `make test` | 執行單元測試和整合測試 |
| `make lint` | 執行程式碼品質檢查 |

## 核心功能

### Email 功能（Gmail API）
- **撰寫郵件**：透過 A2UI 表單收集郵件資訊
- **預覽郵件**：顯示郵件內容預覽，包含寄件人資訊
- **發送郵件**：透過 Gmail API 發送郵件
- **自動簽名**：自動套用 Gmail 帳號的簽名檔設定

### Calendar 功能（Google Calendar API）
- **建立行程**：透過 A2UI 表單收集行程資訊
- **預覽行程**：顯示行程詳細資訊預覽
- **建立事件**：透過 Google Calendar API 建立行程
- **邀請參加者**：自動發送行程邀請給指定的參加者
- **附件支援**：支援新增 Google Drive 文件作為附件

## 技術架構

- **ADK (Agent Development Kit)**: Google 的 Agent 開發框架
- **A2A Protocol**: Agent-to-Agent 通訊協定
- **A2UI Protocol v0.8**: Agent-to-UI 介面定義規範
- **Gmail API**: 發送郵件和取得帳號資訊
- **Google Calendar API**: 管理行事曆事件
- **Gemini 3 Flash**: 使用 Vertex AI 的 Gemini 模型

## 開發指南

### 核心檔案說明

- **app/agent.py**: Agent 主要邏輯，定義 Agent 行為
- **app/agent_executor.py**: Agent 執行器，處理請求和回應
- **app/prompt_builder.py**: Prompt 建構器和 A2UI 模板定義
  - `EMAIL_FORM_TEMPLATE`: 郵件撰寫表單
  - `EMAIL_CONFIRMATION_TEMPLATE`: 郵件預覽卡片
  - `CALENDAR_FORM_TEMPLATE`: 行程建立表單
  - `CALENDAR_CONFIRMATION_TEMPLATE`: 行程預覽卡片
  - `SUCCESS_TEMPLATE`: 成功訊息顯示
- **app/tools/email_tool.py**: Gmail 整合工具
- **app/tools/calendar_tool.py**: Google Calendar 整合工具

### 修改 A2UI 模板

1. 編輯 `app/prompt_builder.py` 中的相應模板常數
2. 重啟 Backend Agent（`make a2a`）
3. 重新觸發前端對話以套用新模板

### 工作流程

#### Email 工作流程
1. 使用者：「我想寄信」
2. Agent 顯示 EMAIL_FORM_TEMPLATE
3. 使用者填寫表單後點擊「Send」
4. Agent 呼叫 `get_sender_email` 工具取得寄件人資訊
5. Agent 顯示 EMAIL_CONFIRMATION_TEMPLATE
6. 使用者點擊「Send email」確認
7. Agent 呼叫 `send_email` 工具發送郵件
8. Agent 顯示 SUCCESS_TEMPLATE

#### Calendar 工作流程
1. 使用者：「幫我建立行程」
2. Agent 顯示 CALENDAR_FORM_TEMPLATE
3. 使用者填寫表單後點擊「Submit」
4. Agent 顯示 CALENDAR_CONFIRMATION_TEMPLATE
5. 使用者點擊「Create Event」確認
6. Agent 呼叫 `create_calendar_event` 工具建立行程
7. Agent 顯示 SUCCESS_TEMPLATE

## 安全性注意事項

- **環境變數**: 絕對不要將 `.env` 檔案提交到版本控制系統
- **OAuth Token**: Refresh Token 具有長期有效性，請妥善保管
- **API 權限**: 僅授予必要的 OAuth 範圍（scopes）

## 疑難排解

### 問題：OAuth 授權失敗
- 確認 Google Cloud Console 中的 OAuth 2.0 憑證設定正確
- 確認已啟用 Gmail API 和 Google Calendar API
- 檢查 `.env` 中的 `GOOGLE_CLIENT_ID` 和 `GOOGLE_CLIENT_SECRET` 是否正確

### 問題：Agent 無法啟動
- 執行 `uv sync` 確保所有依賴已安裝
- 檢查 `.env` 檔案是否存在且格式正確
- 確認虛擬環境已啟動

## 相關資源

- [Google ADK 文件](https://cloud.google.com/products/agent-development-kit)
- [A2A Protocol 規範](https://a2a-protocol.org/)
- [A2UI Protocol 文件](https://a2ui.org/)
- [Gmail API 文件](https://developers.google.com/gmail/api)
- [Google Calendar API 文件](https://developers.google.com/calendar/api)
