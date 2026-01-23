import os
import json
import requests
from playwright.sync_api import sync_playwright

# --- 設定 ---
TARGET_URL = "https://www.gown.utcoop.or.jp/" 
LINE_ACCESS_TOKEN = "RyHSW8Yb1zYUlMNg1Q5a43cFxeaSjF8orn25TB5g4QrJHNYOF/PTuRgVDSsjNYJusACxBAfwWsKJXk+16j8ygPM5JBmSi51sUhYmKyDuS5qJhXmcfVGHv4puUIoBcvhnuFdOZGGpAU5QXPaW0m7M/QdB04t89/1O/w1cDnyilFU="
# ------------

def send_line_broadcast(text):
    url = 'https://api.line.me/v2/bot/message/broadcast'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {LINE_ACCESS_TOKEN}'
    }
    data = {'messages': [{'type': 'text', 'text': text}]}
    requests.post(url, headers=headers, data=json.dumps(data))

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
    if check_stock():
        print("在庫あり：通知を送信します。")
        send_line_broadcast(f"【在庫復活】ガウンの在庫が復活しました！\n{TARGET_URL}")
    else:
        print("在庫なし：今回のチェックを終了します。")
