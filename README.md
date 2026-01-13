# AI Manager Assistant

<div align="center">

<p align="center">
  <img src="assets/adk.png" alt="ADK" height="60"/>
  <img src="assets/a2a.png" alt="A2A" height="60"/>
  <img src="assets/a2ui.png" alt="A2UI" height="60"/>
  <img src="assets/bun.png" alt="Bun" height="60"/>
  <img src="assets/react.png" alt="React" height="60"/>
  <img src="assets/copilotkit.png" alt="CopilotKit" height="60"/>
  <img src="assets/tailwind-css.png" alt="Tailwind CSS" height="60"/>
</p>

</div>

---

## 專案架構

```
/backend/
├── app/
│   ├── tools/               # 共用工具（email_tool, calendar_tool）
│   ├── agent.py             # Agent 核心邏輯
│   ├── agent_executor.py    # Agent 執行器
│   ├── prompt_builder.py    # Prompt 建構器和 A2UI 模板
│   └── .env                 # 環境變數

/frontend/                   # Bun + React 前端
├── src/
│   ├── EmailCalendarAgent.tsx  # 主要 Agent 元件
│   ├── theme.ts                # A2UI 主題配置
│   └── copilotkit-runtime.ts   # CopilotKit 運行時配置
└── styles/
    └── globals.css              # 全域樣式
```

## 設定步驟

### 1. Backend 設定

#### 安裝依賴

```bash
cd backend
uv sync
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

#### 設定環境變數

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

#### 取得 Google Refresh Token

```bash
cd backend
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python ./utils/get_refresh_token.py

or

uv run python ./utils/get_refresh_token.py
```

> 執行後會開啟瀏覽器進行 Google OAuth 授權，授權完成後會在終端顯示 refresh token。

### 2. Frontend 設定

#### 安裝依賴

```bash
cd frontend
bun install
```

## 啟動系統

### 啟動 Backend Agent (Terminal 1)

```bash
cd backend
make a2a
```

- A2A server：`http://localhost:10003`
- Agent Card：`http://localhost:10003/.well-known/agent-card.json`

### 啟動 Frontend (Terminal 2)

```bash
cd frontend
bun dev
```

前端會在 `http://localhost:3000` 啟動。

## 功能特色

### Email 功能
1. **撰寫郵件**：使用者填寫郵件表單（收件人、主題、內容）
2. **預覽郵件**：系統顯示郵件預覽，包含寄件人資訊（自動從 Gmail 取得）
3. **發送郵件**：使用者確認後透過 Gmail API 發送郵件
4. **自動簽名**：自動套用 Gmail 帳號的簽名檔設定

### Calendar 功能
1. **建立行程**：填寫行程表單（標題、時間、地點、描述、參加者、附件）
2. **預覽行程**：系統顯示行程預覽資訊
3. **建立事件**：確認後透過 Google Calendar API 建立行程
4. **邀請參加者**：自動發送行程邀請給指定的參加者
5. **附件支援**：支援新增 Google Drive 文件作為附件

### UI/UX 優化
- ✅ **全寬度輸入框**：表單輸入框自動延伸至整個可用寬度
- ✅ **中文字型優化**：使用系統 Sans-serif 字型，確保中文顯示效果
- ✅ **簡化流程**：移除不必要的「捨棄」按鈕，簡化使用流程
- ✅ **附件格式化**：自動將 JSON 格式的附件轉換為可讀的文字格式

## 技術架構

### Backend
- **ADK (Agent Development Kit)** - Agent 開發框架
- **A2A Protocol** - Agent-to-Agent 通訊協定
- **A2UI Protocol v0.8** - Agent-to-UI 介面定義規範
- **Gmail API** - 發送郵件和取得帳號資訊
- **Google Calendar API** - 管理行事曆事件

### Frontend
- **Bun** - 高效能 JavaScript runtime
- **React 19** - 現代化 UI 框架
- **CopilotKit** - A2A client 和 A2UI renderer
- **@copilotkit/a2ui-renderer** - A2UI Web Components renderer
- **Tailwind CSS** - Utility-first CSS 框架

### A2UI Template 系統
- **EMAIL_FORM_TEMPLATE** - 郵件撰寫表單
- **EMAIL_CONFIRMATION_TEMPLATE** - 郵件預覽卡片
- **CALENDAR_FORM_TEMPLATE** - 行程建立表單
- **CALENDAR_CONFIRMATION_TEMPLATE** - 行程預覽卡片
- **SUCCESS_TEMPLATE** - 成功訊息顯示

## 開發

### Backend 開發

**核心檔案：**
- `app/agent.py` - Agent 主要邏輯
- `app/agent_executor.py` - Agent 執行器
- `app/prompt_builder.py` - Prompt 和 A2UI 模板定義
- `app/tools/email_tool.py` - Gmail 整合
- `app/tools/calendar_tool.py` - Google Calendar 整合

**修改 A2UI 模板：**
1. 編輯 `prompt_builder.py` 中的相應模板常數
2. 重啟 Backend Agent
3. 重新觸發前端對話以套用新模板

### Frontend 開發

**核心檔案：**
- `src/EmailCalendarAgent.tsx` - 主要 Agent 元件
- `src/theme.ts` - A2UI 主題配置
- `src/index.css` - 全域樣式和 A2UI 樣式覆寫
- `src/copilotkit-runtime.ts` - CopilotKit 運行時設定

**自訂 A2UI 樣式：**
- 在 `theme.ts` 中修改 `additionalStyles` 和 `components`
- 在 `index.css` 中添加 CSS 覆寫規則

## 工作流程

### Email 工作流程
1. 使用者：「我想寄信」
2. Agent 顯示 EMAIL_FORM_TEMPLATE
3. 使用者填寫表單後點擊「Send」
4. Agent 呼叫 `get_sender_email` 工具取得寄件人資訊
5. Agent 顯示 EMAIL_CONFIRMATION_TEMPLATE
6. 使用者點擊「Send email」確認
7. Agent 呼叫 `send_email` 工具發送郵件
8. Agent 顯示 SUCCESS_TEMPLATE

### Calendar 工作流程
1. 使用者：「幫我建立行程」
2. Agent 顯示 CALENDAR_FORM_TEMPLATE
3. 使用者填寫表單後點擊「Submit」
4. Agent 顯示 CALENDAR_CONFIRMATION_TEMPLATE
5. 使用者點擊「Create Event」確認
6. Agent 呼叫 `create_calendar_event` 工具建立行程
7. Agent 顯示 SUCCESS_TEMPLATE
