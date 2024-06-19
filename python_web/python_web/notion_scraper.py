import requests
from bs4 import BeautifulSoup
from datetime import datetime
from notion_client import Client
from dotenv import load_dotenv
import os

# .env 파일의 환경변수를 로드합니다
load_dotenv()

# 환경변수에서 API 키와 데이터베이스 ID를 가져옵니다
notion_api_key = os.getenv("NOTION_API_KEY")
database_id = os.getenv("DATABASE_ID")

# 환경 변수를 출력하여 확인합니다 (보안상 실제 배포 시에는 저장되지 않도록 합니다)
print(f"Notion API Key: {notion_api_key}")
print(f"Database ID: {database_id}")

# 노션 클라이언트 초기화
notion = Client(auth=notion_api_key)

import schedule
import time
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from notion_client import Client
from dotenv import load_dotenv
import os

# .env 파일의 환경변수를 로드합니다
load_dotenv()

# 환경변수에서 API 키와 데이터베이스 ID를 가져옵니다
notion_api_key = os.getenv("NOTION_API_KEY")
database_id = os.getenv("DATABASE_ID")

# 노션 클라이언트 초기화
notion = Client(auth=notion_api_key)

# 데이터베이스에 데이터 삽입 함수
def save_to_notion(data):
    # 데이터 형식 확인
    print(f"Preparing to save: {data}")
    
    notion.pages.create(
        parent={"database_id": database_id},
        properties={
            "제목": {"title": [{"text": {"content": data['title']}}]},
            # "내용": {"rich_text": [{"text": {"content": data['content']}}]},  # 내용 부분 제외
            "URL": {"url": data['url']},
            "날짜": {"date": {"start": data['date']}}
        }
    )
    print(f"Saved to Notion: {data['title']}")

# Google 검색 결과 스크래핑 함수
def scrape_google():
    search_url = "https://www.google.com/search"
    params = {
        'q': 'AI education edutech',  # 검색 키워드
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    response = requests.get(search_url, params=params, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch search results: {response.status_code}")
        return []

    # # 검색 결과 HTML 전체를 파일에 저장 (디버깅을 위해)
    # with open('google_search_result.html', 'w', encoding='utf-8') as file:
    #     file.write(response.text)

    soup = BeautifulSoup(response.text, 'html.parser')
    results = []

    # 검색 결과 항목 찾기
    for item in soup.find_all('div', class_='g'):
        title_element = item.find('h3')
        link_element = item.find('a')
        # snippet_element = item.find('span', class_='aCOpRe')  # 내용 부분 제외
        
        if not title_element or not link_element:
            continue
        
        title = title_element.text
        link = link_element['href']
        # snippet = snippet_element.text if snippet_element else ""  # 내용 부분 제외
        
        results.append({"title": title, "link": link, "date": datetime.now().isoformat()})

    print(f"Fetched {len(results)} results from Google")
    for result in results:  # 검색 결과를 출력하여 확인
        print(result)
    return results

# 스케줄러 작업 함수
def job():
    print(f"Job started at {datetime.now()}")
    results = scrape_google()
    if results:
        for result in results:
            print(f"Preparing to save result to Notion: {result}")  # 저장 전 데이터 출력
            save_to_notion({
                "title": result['title'],
                "url": result['link'],
                "date": result['date']
            })
    else:
        print("No results found.")
    print(f"Job finished at {datetime.now()}")

# 매일 8시 30분에 작업 실행
schedule.every().day.at("08:30").do(job)

# 스케줄러 실행 루프
while True:
    schedule.run_pending()
    time.sleep(1)