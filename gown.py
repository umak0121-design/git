import os
import json
import requests
from playwright.sync_api import sync_playwright

# --- 設定 ---
TARGET_URL = "https://www.gown.utcoop.or.jp/" 
LINE_ACCESS_TOKEN = "RyHSW8Yb1zYUlMNg1Q5a43cFxeaSjF8orn25TB5g4QrJHNYOF/PTuRgVDSsjNYJusACxBAfwWsKJXk+16j8ygPM5JBmSi51sUhYmKyDuS5qJhXmcfVGHv4puUIoBcvhnuFdOZGGpAU5QXPaW0m7M/QdB04t89/1O/w1cDnyilFU="
STATUS_FILE = "last_status.json"
# ------------

def send_line_broadcast(text):
    url = 'https://api.line.me/v2/bot/message/broadcast'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {LINE_ACCESS_TOKEN}'
    }
    data = {'messages': [{'type': 'text', 'text': text}]}
    requests.post(url, headers=headers, data=json.dumps(data))

def load_last_status():
    """前回の状態を読み込む（ファイルがなければNone）"""
    if os.path.exists(STATUS_FILE):
        with open(STATUS_FILE, "r") as f:
            try:
                data = json.load(f)
                return data.get("has_stock")
            except:
                return None
    return None

def save_current_status(has_stock):
    """現在の状態をファイルに保存する"""
    with open(STATUS_FILE, "w") as f:
        json.dump({"has_stock": has_stock}, f)

def check_stock():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        try:
            print(f"ページにアクセス中: {TARGET_URL}")
            page.goto(TARGET_URL, wait_until="networkidle")

            print(f"現在のページタイトル: {page.title()}")

            target_selector = 'input[name="shohin_0_L_shohin_stock"]'
            page.wait_for_selector(target_selector, state="attached", timeout=150000)

            target_names = ["shohin_0_L_shohin_stock", "shohin_0_M_shohin_stock"]
            found_stock = False

            for name in target_names:
                locators = page.locator(f'input[name="{name}"]')
                count = locators.count()
                
                stock_value = locators.first.get_attribute("value")
                stock_count = int(stock_value if stock_value else "0")
                if stock_count > 0:
                                print(f"  => 【在庫あり】を検知しました！")
                                found_stock = True

            return found_stock

        except Exception as e:
            print(f"エラーが発生しました: {e}")
            return False
        finally:
            browser.close()

if __name__ == "__main__":

    current_stock_status = check_stock()
    last_stock_status = load_last_status()

    if last_stock_status is None:
        print("初回実行のため、現在の状態を記録します。")
        save_current_status(current_stock_status)

    elif last_stock_status is False and current_stock_status is True:
        print("在庫復活を検知しました。")
        send_line_broadcast(f"【在庫復活】ガウンの在庫が復活しました！\n{TARGET_URL}")
        save_current_status(True)

    elif last_stock_status is True and current_stock_status is False:
        print("在庫消滅を検知しました。")
        send_line_broadcast(f"【在庫切れ】ガウンの在庫がなくなりました。")
        save_current_status(False)

    else:
        print("状態に変化はありません。チェックを終了します。")
