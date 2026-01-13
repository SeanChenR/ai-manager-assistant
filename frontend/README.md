# Frontend - AI Manager Assistant

基於 Bun、React 19 和 CopilotKit 建構的 A2UI 前端介面。

## 專案結構

```
frontend/
├── src/
│   ├── EmailCalendarAgent.tsx  # 主要 Agent 元件
│   ├── theme.ts                # A2UI 主題配置
│   ├── copilotkit-runtime.ts   # CopilotKit 運行時配置
│   ├── index.css               # 全域樣式和 A2UI 樣式覆寫
│   └── main.tsx                # 應用程式進入點
├── styles/
│   └── globals.css             # Tailwind CSS 全域樣式
├── package.json                # 專案依賴
└── bun.lockb                   # Bun 鎖定檔案
```

## 環境需求

開始之前，請確保已安裝：
- **Bun**: 高效能 JavaScript runtime - [安裝說明](https://bun.sh/)
- **Node.js 18+**: 用於相容性（建議使用 Bun）

## 快速開始

### 1. 安裝依賴

```bash
cd frontend
bun install
```

### 2. 啟動開發伺服器

```bash
bun dev
```

前端會在 `http://localhost:3000` 啟動。

### 3. 正式環境執行

```bash
bun start
```

## 技術架構

### 核心技術
- **Bun**: 高效能 JavaScript runtime，比 Node.js 更快
- **React 19**: 最新版本的 React，支援 Server Components
- **CopilotKit**: A2A client 和 A2UI renderer 框架
- **@copilotkit/a2ui-renderer**: A2UI Web Components renderer
- **Tailwind CSS**: Utility-first CSS 框架

### A2UI 整合
- 使用 `themed-a2ui-surface` Web Component 渲染 Agent 介面
- 支援 A2UI Protocol v0.8 規範
- 自訂主題配置和樣式覆寫

## 核心檔案說明

### EmailCalendarAgent.tsx
主要 Agent 元件，負責：
- 連接到 Backend A2A Agent
- 渲染 A2UI 介面
- 處理使用者互動
- 顯示對話訊息

### theme.ts
A2UI 主題配置檔案，包含：
- 元件樣式定義（Card、Button、TextField 等）
- 版面配置設定
- 字型和顏色配置
- 自訂樣式覆寫

### index.css
全域樣式和 A2UI 樣式覆寫，包含：
- 移除 A2UI 預設的最大寬度限制
- 針對 Shadow DOM 的樣式穿透
- 中文字型渲染優化
- 全寬度佈局設定

### copilotkit-runtime.ts
CopilotKit 運行時配置，定義：
- A2A Agent 連接設定
- 運行時行為配置

## 相關資源

- [Bun 文件](https://bun.sh/docs)
- [React 19 文件](https://react.dev/)
- [CopilotKit 文件](https://docs.copilotkit.ai/)
- [A2UI Protocol 規範](https://a2ui.org/)
- [Tailwind CSS 文件](https://tailwindcss.com/docs)

## 專案建立資訊

本專案基於 `bun init` 建立，使用 Bun v1.3.5。[Bun](https://bun.com) 是一個快速的全方位 JavaScript runtime。
