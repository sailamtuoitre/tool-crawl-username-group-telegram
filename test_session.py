import os
import asyncio
from dotenv import load_dotenv
from telethon import TelegramClient

# Load environment variables
load_dotenv()

API_ID = os.getenv('TELEGRAM_API_ID')
API_HASH = os.getenv('TELEGRAM_API_HASH')
API_PHONE = os.getenv('TELEGRAM_PHONE')

async def main():
    print("--- Telegram Session Verification Test ---")
    # Chúng ta sử dụng đúng tên session 'session_hybrid' để kiểm tra file hiện có
    client = TelegramClient('session_hybrid', API_ID, API_HASH)
    
    print("[*] Đang kết nối tới Telegram sử dụng session hiện tại...")
    try:
        await client.start(phone=API_PHONE)
        
        print("[*] Đang gửi tin nhắn thử nghiệm tới 'Saved Messages' (Tin nhắn lưu trữ) của bạn...")
        await client.send_message('me', '🚀 Hello! Đây là tin nhắn kiểm tra từ Telegram Scraper Tool. Nếu bạn nhận được tin nhắn này, nghĩa là kết nối API và Session của bạn đang hoạt động HOÀN HẢO.')
        
        print("[+] Gửi tin nhắn thành công!")
        print("[+] KẾT QUẢ: Tool của bạn đã sẵn sàng để crawl dữ liệu.")
        
    except Exception as e:
        print(f"[!] Lỗi khi kiểm tra: {e}")
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
