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

# 검색할 키워드 리스트
keywords = ["ai", "에듀테크", "인공지능"]

for keyword in keywords:
    # Bing 검색 결과 페이지 URL
    url = f"https://www.bing.com/search?q={keyword}&shm=cr&form=DEEPSH&shmgid=C486CB19438D907AFD6509DDC5158868&shajax=1"

    # 검색 결과 HTML 가져오기
    response = requests.get(url)
    html = response.text

    # HTML 파싱하기
    soup = BeautifulSoup(html, "html.parser")

    # 게시물 정보 추출하기
    posts = []
    for post in soup.select(".b_algo"):
        title = post.select_one("h2 a").text.strip()
        content = post.select_one(".b_caption p").text.strip()
        post_url = post.select_one("h2 a")["href"]
        date = datetime.now()  # Bing does not provide date information, so we use the current date and time
        
        posts.append({
            "title": title,
            "content": content,
            "url": post_url,
            "date": date
        })

    # 게시물을 노션 페이지로 매핑하기
    for post in posts:
        new_page = {
            "제목": {"title": [{"text": {"content": post["title"]}}]},
            "내용": {"rich_text": [{"text": {"content": post["content"]}}]},
            "URL": {"url": post["url"]},
            "날짜": {"date": {"start": post["date"].isoformat()}}
        }
        
        # 노션 데이터베이스에 페이지 추가하기
        notion.pages.create(parent={"database_id": database_id}, properties=new_page)

    print(f"{keyword} 검색 결과 {len(posts)}개의 게시물이 노션 데이터베이스에 추가되었습니다.")
