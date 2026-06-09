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
        
        found_links = set()
        
    
        pattern_direct = r"(https?://(?:discord\.gg|discord\.com/invite)/[a-zA-Z0-9-]+)"
        direct_links = re.findall(pattern_direct, response.text)
        for link in direct_links:
            found_links.add(link)
            
        pattern_disboard = r"/server/join/[0-9]+"
        disboard_paths = re.findall(pattern_disboard, response.text)
        for path in disboard_paths:
            
            full_url = f"https://disboard.org{path}"
            found_links.add(full_url)
            
        return list(found_links)
    
    except Exception as e:
        print(f"スクレイピング中にエラーが発生しました: {e}")
        return []

def main():
    if not WEBHOOK_URL or not SCRAPER_API_KEY:
        print("エラー: Webhook URLまたはScraperAPI Keyが設定されていません。")
        return

  
    page_num = ((RUN_NUMBER - 1) % 10) + 1
    target_url = f"https://disboard.org/ja/search?sort=-member_count&page={page_num}"
    print(f"【実行回数: {RUN_NUMBER}】 {page_num}ページ目を検索中: {target_url}")

    unique_links = find_invite_links(target_url)

    if not unique_links:
        print("確認結果: 招待リンクは1つも見つかりませんでした。")
        return

    print(f"確認結果: {len(unique_links)}個のリンクを発見しました。送信を準備します。")

  
    message = ""
    for link in unique_links:
        if len(message) + len(link) + 1 <= 2000:
            message += link + "\n"
        else:
            break

    
    try:
        res = requests.post(WEBHOOK_URL, json={"content": message.strip()})
        res.raise_for_status()
        print("Discordへ正常に送信されました！")
    except Exception as e:
        print(f"Discordへの送信中にエラーが発生しました: {e}")

if __name__ == "__main__":
    main()
