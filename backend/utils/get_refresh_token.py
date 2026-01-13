import os

from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow

# 載入環境變數
load_dotenv()

# 從環境變數讀取 Google OAuth 憑證
CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")

if not CLIENT_ID or not CLIENT_SECRET:
    raise ValueError(
        "請在 .env 檔案中設定 GOOGLE_CLIENT_ID 和 GOOGLE_CLIENT_SECRET\n"
        "範例：\n"
        "GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com\n"
        "GOOGLE_CLIENT_SECRET=your_client_secret"
    )

# 設定 OAuth Client 配置
CLIENT_CONFIG = {
    "installed": {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
    }
}

# 2. 設定權限範圍 (Scopes)，必須與你 EmailService 裡的一致
SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.settings.basic",
    "https://www.googleapis.com/auth/calendar",
]


def get_refresh_token():
    # 建立授權流程
    flow = InstalledAppFlow.from_client_config(CLIENT_CONFIG, SCOPES)

    # 這行程式碼會自動打開瀏覽器，請在瀏覽器中登入並授權
    print("正在開啟瀏覽器進行授權...")
    creds = flow.run_local_server(port=0)

    print("\n" + "=" * 50)
    print("成功取得憑證！")
    print("你的 Refresh Token 是：")
    print(creds.refresh_token)
    print("=" * 50)


if __name__ == "__main__":
    get_refresh_token()
