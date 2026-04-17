import time
import os

LOG_FILE = "app.log"

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def show_all_logs():
    if not os.path.exists(LOG_FILE):
        print(f"[!] Log file '{LOG_FILE}' not found.")
        return
    with open(LOG_FILE, "r", encoding='utf-8') as f:
        print(f"--- Full Log Content ({LOG_FILE}) ---")
        print(f.read())

def show_errors():
    if not os.path.exists(LOG_FILE):
        print(f"[!] Log file '{LOG_FILE}' not found.")
        return
    with open(LOG_FILE, "r", encoding='utf-8') as f:
        print(f"--- Error Logs Only ---")
        for line in f:
            if "[ERROR]" in line or "[CRITICAL]" in line:
                print(line.strip())

def tail_logs():
    if not os.path.exists(LOG_FILE):
        print(f"[!] Log file '{LOG_FILE}' not found. Waiting for logs...")
    
    print(f"--- Real-time Log Tailing (Press Ctrl+C to stop) ---")
    try:
        with open(LOG_FILE, "r", encoding='utf-8') as f:
            # Go to the end of the file
            f.seek(0, 2)
            while True:
                line = f.readline()
                if not line:
                    time.sleep(0.5)
                    continue
                print(line.strip())
    except KeyboardInterrupt:
        print("\n[*] Stopped tailing logs.")
    except Exception as e:
        print(f"[!] Error: {e}")

def main():
    while True:
        print("\n=== Telegram Crawler Log Viewer ===")
        print("1. Xem toàn bộ log (Show All)")
        print("2. Chỉ xem lỗi (Show Errors Only)")
        print("3. Theo dõi log thời gian thực (Tail Real-time)")
        print("4. Thoát (Exit)")
        
        choice = input("\nChọn (1-4): ")
        
        if choice == '1':
            clear_screen()
            show_all_logs()
        elif choice == '2':
            clear_screen()
            show_errors()
        elif choice == '3':
            clear_screen()
            tail_logs()
        elif choice == '4':
            print("Tạm biệt!")
            break
        else:
            print("[!] Lựa chọn không hợp lệ.")

if __name__ == "__main__":
    main()
