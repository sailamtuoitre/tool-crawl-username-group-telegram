import os
import csv
import asyncio
import requests
import logging
from datetime import datetime
from dotenv import load_dotenv
from telethon import TelegramClient, events
from DrissionPage import ChromiumPage, ChromiumOptions

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("app.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Genlogin Configuration
GENLOGIN_USERNAME = os.getenv('GENLOGIN_USERNAME')
GENLOGIN_PASSWORD = os.getenv('GENLOGIN_PASSWORD')
GENLOGIN_PROFILE_ID = os.getenv('GENLOGIN_PROFILE_ID')
# Sử dụng 127.0.0.1 để tránh lỗi phân giải DNS localhost trên một số hệ thống Windows
GENLOGIN_BASE_URL = os.getenv('GENLOGIN_BASE_URL', 'http://127.0.0.1:55550')

# Telegram API Configuration
API_ID = os.getenv('TELEGRAM_API_ID')
API_HASH = os.getenv('TELEGRAM_API_HASH')
API_PHONE = os.getenv('TELEGRAM_PHONE')
GROUP_USERNAME = os.getenv('TELEGRAM_GROUP_USERNAME', 'beyondercryptochat')
GROUP_URL = os.getenv('TELEGRAM_GROUP_URL', f'https://t.me/{GROUP_USERNAME}')
CSV_FILENAME = os.getenv('CSV_FILENAME', 'scraped_users.csv')

def save_to_csv(data):
    """Saves user data to a CSV file."""
    file_exists = os.path.isfile(CSV_FILENAME)
    try:
        with open(CSV_FILENAME, mode='a', newline='', encoding='utf-8') as f:
            # Lưu các cột cần thiết: Thời gian, Username, Tin nhắn
            writer = csv.DictWriter(f, fieldnames=['timestamp', 'username', 'message'])
            if not file_exists:
                writer.writeheader()
            writer.writerow(data)
    except Exception as e:
        logger.error(f"Failed to save to CSV: {e}")

def login_genlogin():
    logger.info("Logging into Genlogin API...")
    url = f"{GENLOGIN_BASE_URL}/backend/auth/login"
    payload = {"username": GENLOGIN_USERNAME, "password": GENLOGIN_PASSWORD}
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        resp_json = response.json()
        
        # Thử lấy token ở root hoặc trong data
        token = resp_json.get('access_token') or resp_json.get('data', {}).get('access_token')
        
        if not token:
            logger.error(f"Login response did not contain access_token: {resp_json}")
            raise Exception("Access token missing in login response.")
            
        logger.info(f"Genlogin authenticated successfully. Token length: {len(token)}")
        # Log 5 ký tự đầu/cuối để debug (không log hết để bảo mật)
        logger.info(f"Token preview: {token[:5]}...{token[-5:]}")
        return token
    except Exception as e:
        logger.error(f"Genlogin Auth Error: {e}")
        raise

def start_profile(token, profile_id):
    # Một số phiên bản Genlogin yêu cầu token trong header 'token' hoặc 'Authorization'
    headers = {
        "Authorization": f"Bearer {token}",
        "token": token,
        "Content-Type": "application/json"
    }
    
    # Bước 1: Kiểm tra xem Profile có đang chạy sẵn không
    logger.info(f"Checking if profile {profile_id} is already running...")
    try:
        running_url = f"{GENLOGIN_BASE_URL}/backend/profiles/running"
        running_resp = requests.get(running_url, headers=headers)
        if running_resp.status_code == 200:
            running_profiles = running_resp.json().get('data', [])
            for p in running_profiles:
                if str(p.get('id')) == str(profile_id):
                    ws_endpoint = p.get('wsEndpoint')
                    if ws_endpoint:
                        logger.info(f"Profile {profile_id} is already running. Using existing WS: {ws_endpoint}")
                        return ws_endpoint.split('/')[2]
    except Exception as e:
        logger.warning(f"Could not check running profiles: {e}")

    # Bước 2: Nếu chưa chạy thì mới tiến hành Start
    logger.info(f"Starting Genlogin profile {profile_id}...")
    url = f"{GENLOGIN_BASE_URL}/backend/profiles/{profile_id}/start"
    try:
        response = requests.put(url, headers=headers)
        if response.status_code == 500:
            error_detail = response.text
            logger.error(f"!!! LỖI 500 TỪ GENLOGIN API !!!")
            logger.error(f"Chi tiết từ Server: {error_detail}")
            
            # Thử thêm token vào query string nếu header bị lỗi
            logger.info("Attempting to start with token in query string...")
            retry_url = f"{url}?token={token}"
            response = requests.put(retry_url, headers=headers)
            
            if response.status_code == 500:
                raise Exception(f"Genlogin 500 Error: {response.text}")
            
        response.raise_for_status()
        data = response.json()
        
        ws_endpoint = data.get('wsEndpoint') or data.get('data', {}).get('wsEndpoint')
        if not ws_endpoint:
            raise Exception("wsEndpoint missing in response.")

        logger.info(f"Profile started successfully. WS: {ws_endpoint}")
        address = ws_endpoint.split('/')[2]
        return address
    except Exception as e:
        logger.error(f"Failed to start profile: {e}")
        raise

def run_drission_ui(address):
    logger.info(f"Connecting DrissionPage to {address}...")
    try:
        co = ChromiumOptions().set_address(address)
        page = ChromiumPage(co)
        logger.info(f"Navigating to {GROUP_URL}...")
        page.get(GROUP_URL)
        logger.info("Browser UI is ready.")
        return page
    except Exception as e:
        logger.error(f"DrissionPage Error: {e}")
        raise

async def run_telethon_listener():
    logger.info(f"Initializing Telethon listener for @{GROUP_USERNAME}...")
    try:
        client = TelegramClient('session_hybrid', API_ID, API_HASH)

        @client.on(events.NewMessage(chats=GROUP_USERNAME))
        async def handler(event):
            sender = await event.get_sender()
            if not sender: return

            # Lấy username, nếu không có thì ghi chú là No_Username
            raw_username = getattr(sender, 'username', None)
            username = f"@{raw_username}" if raw_username else "No_Username"

            data = {
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'username': username,
                'message': event.text.replace('\n', ' ')
            }
            
            logger.info(f"[CHAT] {data['username']}: {data['message'][:50]}...")
            save_to_csv(data)

        # Sử dụng số điện thoại từ .env để tự động hóa phần nào nếu chưa có session
        await client.start(phone=API_PHONE)
        logger.info("Telethon is listening...")
        await client.run_until_disconnected()
    except Exception as e:
        logger.error(f"Telethon Error: {e}")
        raise

async def main():
    try:
        # 1. Genlogin & Browser UI
        token = login_genlogin()
        address = start_profile(token, GENLOGIN_PROFILE_ID)
        run_drission_ui(address)
        
        # 2. Telethon Real-time Crawling
        await run_telethon_listener()
        
    except Exception as e:
        logger.critical(f"Main Loop Fatal Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
