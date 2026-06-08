import os
import re
import requests


WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")
SCRAPER_API_KEY = os.environ.get("SCRAPER_API_KEY")
RUN_NUMBER = int(os.environ.get("RUN_NUMBER", 1))

def find_invite_links(target_url):
    api_url = "http://api.scraperapi.com/"
    params = {
        "api_key": SCRAPER_API_KEY,
        "url": target_url,
        "render": "true" 
    }
    
    try:
        response = requests.get(api_url, params=params, timeout=60)
        response.raise_for_status()
        
        pattern = r"(https?://(?:discord\.gg|discord\.com/invite)/[a-zA-Z0-9-]+)"
        links = set(re.findall(pattern, response.text))
        return list(links)
    
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        return []

def main():
    if not WEBHOOK_URL or not SCRAPER_API_KEY:
        print("Webhook URLまたはScraperAPI Keyが設定されていません。")
        return

    
    page_num = ((RUN_NUMBER - 1) % 10) + 1
    
    target_url = f"https://disboard.org/ja/search?sort=-member_count&page={page_num}"
    print(f"【実行回数: {RUN_NUMBER}】 {page_num}ページ目を検索します: {target_url}")

    unique_links = find_invite_links(target_url)

    if not unique_links:
        print("新しい招待リンクは見つかりませんでした。")
        return

   
    message = ""
    for link in unique_links:
      
        if len(message) + len(link) + 1 <= 2000:
            message += link + "\n"
        else:
            break

    
    requests.post(WEBHOOK_URL, json={"content": message.strip()})
    print("Discordへ送信完了！")

if __name__ == "__main__":
    main()
