# v1

# import os
# import requests
# from googleapiclient.discovery import build
# import openai
# from notion_client import Client
# import logging
# from dotenv import load_dotenv
# from datetime import datetime, timedelta
# import re
# import isodate
# import xml.etree.ElementTree as ET  # To parse YouTube captions

# # Load environment variables
# load_dotenv()

# notion_api_key = os.getenv("NOTION_API_KEY")
# database_id = os.getenv("DATABASE_ID")
# youtube_key = os.getenv("YOUTUBE_API_KEY")
# openai_key = os.getenv("OPENAI_API_KEY")

# assert notion_api_key, "Environment variable NOTION_API_KEY is missing"
# assert database_id, "Environment variable DATABASE_ID is missing"
# assert youtube_key, "Environment variable YOUTUBE_API_KEY is missing"
# assert openai_key, "Environment variable OPENAI_API_KEY is missing"

# # Logging the loaded environment variables (avoid logging sensitive info in production)
# logging.info(f"Loaded DATABASE_ID: {database_id}")

# # Initialize Notion client
# notion = Client(auth=notion_api_key)

# # Get publishedAfter timestamp for filtering YouTube videos uploaded in the last day
# one_day_ago = (datetime.utcnow() - timedelta(days=1)).isoformat("T") + "Z"

# # Function to check if a video title already exists in the Notion database
# def is_video_already_added(title):
#     query = {
#         "filter": {
#             "property": "제목",
#             "title": {
#                 "contains": title,
#             }
#         }
#     }
    
#     try:
#         response = notion.databases.query(database_id=database_id, **query)
#         return len(response["results"]) > 0
#     except Exception as e:
#         logging.error(f"Notion API error while checking for duplicate: {str(e)}")
#         return False

# # Function to get video details, including title, duration, and published date
# def get_video_details(video_id):
#     youtube = build('youtube', 'v3', developerKey=youtube_key)
#     try:
#         video_response = youtube.videos().list(
#             id=video_id,
#             part='snippet,contentDetails'
#         ).execute()
#         video = video_response['items'][0]
#         title = video['snippet']['title']
#         published_at = video['snippet']['publishedAt']
#         duration = isodate.parse_duration(video['contentDetails']['duration'])

#         # Use regular expressions to clean the title
#         clean_title = re.sub(r'[^a-zA-Z0-9가-힣\s]', '', title).strip()

#         # Convert duration to minutes and seconds
#         total_seconds = int(duration.total_seconds())
#         minutes, seconds = divmod(total_seconds, 60)
#         duration_str = f"{minutes}분 {seconds}초"

#         return {
#             'title': clean_title,
#             'duration': duration_str,
#             'published_at': published_at[:10],  # YYYY-MM-DD format
#         }
#     except Exception as e:
#         logging.error(f"YouTube API error while getting video details: {str(e)}")
#         return None

# # Function to get captions for a video
# def get_video_captions(video_id):
#     youtube = build('youtube', 'v3', developerKey=youtube_key)
#     try:
#         captions_response = youtube.captions().list(
#             part='id',
#             videoId=video_id
#         ).execute()
#         if 'items' in captions_response and len(captions_response['items']) > 0:
#             caption_id = captions_response['items'][0]['id']
#             caption_response = youtube.captions().download(
#                 id=caption_id,
#                 tfmt='srt'
#             ).execute()

#             # Parse the caption string (SRT format) to get the script
#             root = ET.fromstring(caption_response)
#             captions = ' '.join([elem.text for elem in root.findall('.//text')])
#             return captions
#         else:
#             return None
#     except Exception as e:
#         logging.error(f"YouTube API error while getting captions: {str(e)}")
#         return None

# # Function to summarize the video script and extract keywords
# def summarize_and_extract_keywords(script):
#     openai.api_key = openai_key
#     try:
#         response = openai.ChatCompletion.create(
#             model='gpt-4',
#             messages=[
#                 {"role": "system", "content": "Summarize the following text in Korean."},
#                 {"role": "user", "content": script}
#             ],
#             max_tokens=500,
#             temperature=0.7
#         )
#         summary = response.choices[0]['message']['content'].strip()
        
#         # Extracting keywords from the summary
#         keywords_response = openai.ChatCompletion.create(
#             model='gpt-4',
#             messages=[
#                 {"role": "system", "content": "Extract 3 to 5 important keywords from the following summary in Korean. Only provide keywords without any extra text or punctuation."},
#                 {"role": "user", "content": summary}
#             ],
#             max_tokens=50,
#             temperature=0.7
#         )
#         keywords = [kw.strip() for kw in keywords_response.choices[0]['message']['content'].strip().split('\n') if kw.strip()]
        
#         # Limit each keyword to 100 characters max and clean up keywords
#         keywords = [re.sub(r'[^\w\s]', '', kw[:100]) for kw in keywords]
        
#         return summary, keywords
    
#     except Exception as e:
#         logging.error(f'OpenAI API error: {str(e)}')
#         return None, None

# # Function to map data to Notion pages and add to the database
# def add_to_notion(data):
#     new_page = {
#         '제목': {
#             'title': [{'text': {'content': data['title']}}]
#         },
#         '내용': {
#             'rich_text': [{'text': {'content': data['summary']}}]
#         },
#         'URL': {
#             'url': data['url']
#         },
#         '키워드': {
#             'rich_text': [{'text': {'content': ', '.join(data['keywords'])}}]
#         },
#         '총 시간': {
#             'rich_text': [{'text': {'content': data['duration']}}]
#         },
#         '등록 날짜': {
#             'date': {'start': data['published_at']}
#         }
#     }
    
#     try:
#         response = notion.pages.create(parent={'database_id': database_id}, properties=new_page)
#         logging.info(f'Added video to Notion: {data["title"]}')
#     except Exception as e:
#         logging.error(f'Notion API error: {str(e)}')

# # Implementing error handling and logging
# logging.basicConfig(filename='scraper.log', level=logging.INFO)

# def main():
#     keywords = ['ai', '에듀테크']
#     for keyword in keywords:
#         try:
#             youtube = build('youtube', 'v3', developerKey=youtube_key)
#             search_response = youtube.search().list(
#                 q=keyword,
#                 type='video',
#                 part='id,snippet',
#                 maxResults=5,
#                 publishedAfter=one_day_ago
#             ).execute()

#             videos = search_response.get('items', [])
#             logging.info(f'Found {len(videos)} videos for keyword: {keyword}')
            
#             for video in videos:
#                 video_id = video['id']['videoId']
#                 video_details = get_video_details(video_id)
#                 captions = get_video_captions(video_id)

#                 if video_details and captions and not is_video_already_added(video_details['title']):
#                     summary, keywords = summarize_and_extract_keywords(captions)
#                     if summary and keywords:
#                         video_details.update({
#                             'summary': summary,
#                             'keywords': keywords,
#                             'url': f'https://www.youtube.com/watch?v={video_id}'
#                         })
#                         add_to_notion(video_details)
#                     else:
#                         logging.warning(f'Failed to summarize video: {video_details["title"]}')
#                 else:
#                     if not captions:
#                         logging.info(f'No captions available for video: {video_details["title"]}')
#                     else:
#                         logging.info(f'Skipping duplicate or invalid video: {video_details["title"]}')
                    
#             logging.info(f'Successfully processed {len(videos)} videos for keyword: {keyword}')
#         except Exception as e:
#             logging.error(f'An error occurred for keyword {keyword}: {str(e)}')

# if __name__ == '__main__':
#     main()

# v2

# import os
# from google_auth_oauthlib.flow import InstalledAppFlow
# from google.auth.transport.requests import Request
# from google.oauth2.credentials import Credentials
# from googleapiclient.discovery import build
# import openai
# from notion_client import Client
# import logging
# from dotenv import load_dotenv
# from datetime import datetime, timedelta
# import re
# import isodate

# # Load environment variables
# load_dotenv()

# notion_api_key = os.getenv("NOTION_API_KEY")
# database_id = os.getenv("DATABASE_ID")
# openai_key = os.getenv("OPENAI_API_KEY")

# # Ensure these variables are set
# assert notion_api_key, "NOTION_API_KEY 환경 변수가 설정되지 않았습니다"
# assert database_id, "DATABASE_ID 환경 변수가 설정되지 않았습니다"
# assert openai_key, "OPENAI_API_KEY 환경 변수가 설정되지 않았습니다"

# logging.basicConfig(level=logging.INFO)
# logging.info(f"로딩된 DATABASE_ID: {database_id}")

# notion = Client(auth=notion_api_key)
# one_day_ago = (datetime.utcnow() - timedelta(days=1)).isoformat("T") + "Z"
# SCOPES = ['https://www.googleapis.com/auth/youtube.force-ssl']

# def get_authenticated_service():
#     creds = None
#     token_path = os.path.join(os.path.dirname(__file__), 'token.json')
#     client_secret_path = os.path.join(os.path.dirname(__file__), 'client_secret.json')

#     if os.path.exists(token_path):
#         creds = Credentials.from_authorized_user_file(token_path, SCOPES)
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file(client_secret_path, SCOPES)
#             creds = flow.run_local_server(port=0)
#         with open(token_path, 'w') as token:
#             token.write(creds.to_json())

#     return build('youtube', 'v3', credentials=creds)

# def is_video_already_added(title):
#     query = {"filter": {"property": "제목", "title": {"contains": title}}}
#     try:
#         response = notion.databases.query(database_id=database_id, **query)
#         return len(response["results"]) > 0
#     except Exception as e:
#         logging.error(f"Notion API 오류(중복 확인 중): {str(e)}")
#         return False

# def get_video_details(youtube, video_id):
#     try:
#         video_response = youtube.videos().list(id=video_id, part='snippet,contentDetails').execute()
#         video = video_response['items'][0]
#         title = video['snippet']['title']
#         published_at = video['snippet']['publishedAt']
#         duration = isodate.parse_duration(video['contentDetails']['duration'])
#         description = video['snippet']['description']

#         clean_title = re.sub(r'[^a-zA-Z0-9가-힣\s]', '', title).strip()
#         total_seconds = int(duration.total_seconds())
#         minutes, seconds = divmod(total_seconds, 60)
#         duration_str = f"{minutes}분 {seconds}초"

#         return {
#             'title': clean_title,
#             'duration': duration_str,
#             'published_at': published_at[:10],
#             'description': description
#         }
#     except Exception as e:
#         logging.error(f"YouTube API 오류(비디오 정보 가져오기 중): {str(e)}")
#         return None

# def get_video_captions(youtube, video_id):
#     try:
#         captions_response = youtube.captions().list(part='id', videoId=video_id).execute()
#         if 'items' in captions_response and len(captions_response['items']) > 0:
#             caption_id = captions_response['items'][0]['id']
#             caption_data = youtube.captions().download(id=caption_id, tfmt='srt').execute()
#             return caption_data.decode('utf-8')
#         else:
#             return None
#     except Exception as e:
#         logging.error(f"YouTube API 오류(자막 가져오기 중): {str(e)}")
#         return None

# def summarize_and_extract_keywords(script):
#     openai.api_key = openai_key
#     try:
#         response = openai.ChatCompletion.create(
#             model='gpt-4',
#             messages=[
#                 {"role": "system", "content": "다음 텍스트를 보고 이 영상의 주요 내용을 한국어 2문장으로 요약해 주세요."},
#                 {"role": "user", "content": script}
#             ],
#             max_tokens=700,
#             temperature=0.7
#         )
#         summary = response.choices[0].message['content'].strip()
        
#         keywords_response = openai.ChatCompletion.create(
#             model='gpt-4',
#             messages=[
#                 {"role": "system", "content": "다음 요약 텍스트에서 중요한 키워드를 3~5개 추출해 주세요. '키워드', 'keyword'와 같은 텍스트 없이 키워드만 제시하세요"},
#                 {"role": "user", "content": summary}
#             ],
#             max_tokens=50,
#             temperature=0.7
#         )
#         keywords = [kw.strip() for kw in keywords_response.choices[0].message['content'].strip().split('\n') if kw.strip()]
#         keywords = [re.sub(r'[^\w\s]', '', kw[:100]) for kw in keywords]
#         # 태그 형식으로 변환
#         keywords = [f"#{kw}" for kw in keywords]
#         keywords_str = ', '.join(keywords)

#         return summary, keywords_str
#     except Exception as e:
#         logging.error(f'OpenAI API 오류: {str(e)}')
#         return None, None

# def add_to_notion(data):
#     new_page = {
#         '제목': {'title': [{'text': {'content': data['title']}}]},
#         '내용': {'rich_text': [{'text': {'content': data['summary']}}]},
#         'URL': {'url': data['url']},
#         '키워드': {'rich_text': [{'text': {'content': data['keywords']}}]},  # 태그 형식으로 변환된 문자열 사용
#         '총 시간': {'rich_text': [{'text': {'content': data['duration']}}]},
#         '등록 날짜': {'date': {'start': data['published_at']}}
#     }
#     try:
#         response = notion.pages.create(parent={'database_id': database_id}, properties=new_page)
#         logging.info(f'비디오가 노션에 추가되었습니다: {data["title"]}')
#     except Exception as e:
#         logging.error(f'Notion API 오류: {str(e)}')

# logging.basicConfig(filename='scraper.log', level=logging.INFO)

# def main():
#     youtube = get_authenticated_service()
#     keywords = [input("검색 키워드 : ")]
#     # keywords = ['ai', '에듀테크']
#     for keyword in keywords:
#         try:
#             search_response = youtube.search().list(q=keyword, type='video', part='id,snippet', maxResults=2, publishedAfter=one_day_ago).execute()
#             videos = search_response.get('items', [])
#             logging.info(f'{keyword} 키워드로 {len(videos)}개의 비디오를 찾았습니다')
#             for video in videos:
#                 video_id = video['id']['videoId']
#                 video_details = get_video_details(youtube, video_id)
#                 captions = get_video_captions(youtube, video_id)
#                 if video_details and not captions and not is_video_already_added(video_details['title']):
#                     logging.info(f'자막이 없으므로 비디오 설명을 요약에 사용합니다: {video_details["title"]}')
#                     script = video_details.get('description', 'No description available')
#                 else:
#                     script = captions
#                 if video_details and script:
#                     summary, keywords = summarize_and_extract_keywords(script)
#                     if summary and keywords:
#                         video_details.update({'summary': summary, 'keywords': keywords, 'url': f'https://www.youtube.com/watch?v={video_id}'})
#                         add_to_notion(video_details)
#                     else:
#                         logging.warning(f'비디오 요약 실패: {video_details["title"]}')
#                 else:
#                     logging.info(f'유효하지 않은 비디오 건너뛰기: {video_details.get("title", video_id)}')
#             logging.info(f'{keyword} 키워드로 {len(videos)}개의 비디오 처리가 완료되었습니다')
#         except Exception as e:
#             logging.error(f'{keyword} 키워드 처리 중 오류 발생: {str(e)}')

# if __name__ == '__main__':
#     main()


#v3

import os
import logging
import re
import isodate
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from transformers import pipeline
import openai
from notion_client import Client
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

notion_api_key = os.getenv("NOTION_API_KEY")
database_id = os.getenv("DATABASE_ID")
openai_key = os.getenv("OPENAI_API_KEY")

assert notion_api_key, "NOTION_API_KEY environment variable is missing"
assert database_id, "DATABASE_ID environment variable is missing"
assert openai_key, "OPENAI_API_KEY environment variable is missing"

logging.basicConfig(level=logging.INFO)
logging.info(f"Loaded DATABASE_ID: {database_id}")

notion = Client(auth=notion_api_key)
one_day_ago = (datetime.utcnow() - timedelta(days=1)).isoformat("T") + "Z"
SCOPES = ['https://www.googleapis.com/auth/youtube.force-ssl']

# Load AI model
similarity_model = pipeline("feature-extraction", model="sentence-transformers/all-MiniLM-L6-v2")

def get_authenticated_service():
    creds = None
    token_path = os.path.join(os.path.dirname(__file__), 'token.json')
    client_secret_path = os.path.join(os.path.dirname(__file__), 'client_secret.json')

    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secret_path, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, 'w') as token:
            token.write(creds.to_json())

    return build('youtube', 'v3', credentials=creds)

def is_video_already_added(title):
    query = {"filter": {"property": "제목", "title": {"contains": title}}}
    try:
        response = notion.databases.query(database_id=database_id, **query)
        return len(response["results"]) > 0
    except Exception as e:
        logging.error(f"Notion API error while checking for duplicate: {str(e)}")
        return False

def get_video_details(youtube, video_id):
    try:
        video_response = youtube.videos().list(id=video_id, part='snippet,contentDetails').execute()
        video = video_response['items'][0]
        title = video['snippet']['title']
        published_at = video['snippet']['publishedAt']
        duration = isodate.parse_duration(video['contentDetails']['duration'])
        description = video['snippet']['description']

        clean_title = re.sub(r'[^a-zA-Z0-9가-힣\s]', '', title).strip()
        total_seconds = int(duration.total_seconds())
        minutes, seconds = divmod(total_seconds, 60)
        duration_str = f"{minutes}분 {seconds}초"

        return {
            'title': clean_title,
            'duration': duration_str,
            'published_at': published_at[:10],
            'description': description
        }
    except Exception as e:
        logging.error(f"YouTube API error while getting video details: {str(e)}")
        return None

def get_video_captions(youtube, video_id):
    try:
        captions_response = youtube.captions().list(part='id', videoId=video_id).execute()
        if 'items' in captions_response and len(captions_response['items']) > 0:
            caption_id = captions_response['items'][0]['id']
            caption_data = youtube.captions().download(id=caption_id, tfmt='srt').execute()
            return caption_data.decode('utf-8')
        else:
            return None
    except Exception as e:
        logging.error(f"YouTube API error while getting captions: {str(e)}")
        return None

def compute_similarity(text1, text2):
    encodings1 = similarity_model(text1)
    encodings2 = similarity_model(text2)
    similarity = (sum(e1 * e2 for e1, e2 in zip(encodings1[0][0], encodings2[0][0])) / 
                  (sum(e**2 for e in encodings1[0][0])**0.5 * sum(e**2 for e in encodings2[0][0])**0.5))
    return similarity

def filter_videos_by_similarity(videos, keyword, threshold=0.5):
    filtered_videos = []
    for video in videos:
        title = video['snippet']['title']
        description = video['snippet']['description']
        combined_text = f"{title} {description}"
        similarity = compute_similarity(combined_text, keyword)
        if similarity > threshold:
            filtered_videos.append(video)
    return filtered_videos

def summarize_and_extract_keywords(script):
    openai.api_key = openai_key
    try:
        response = openai.ChatCompletion.create(
            model='gpt-4',
            messages=[
                {"role": "system", "content": "다음 텍스트를 보고 이 영상의 주요 내용을 한국어 2문장으로 요약해 주세요."},
                {"role": "user", "content": script}
            ],
            max_tokens=500,
            temperature=0.7
        )
        summary = response.choices[0].message['content'].strip()
        
        keywords_response = openai.ChatCompletion.create(
            model='gpt-4',
            messages=[
                {"role": "system", "content": "다음 요약 텍스트에서 중요한 키워드를 3~5개 추출해 주세요. '키워드', 'keyword'와 같은 텍스트 없이 키워드만 제시하세요"},
                {"role": "user", "content": summary}
            ],
            max_tokens=50,
            temperature=0.7
        )
        keywords = [kw.strip() for kw in keywords_response.choices[0].message['content'].strip().split('\n') if kw.strip()]
        keywords = [re.sub(r'[^\w\s]', '', kw[:100]) for kw in keywords]
        keywords = [f"#{kw}" for kw in keywords]
        keywords_str = ', '.join(keywords)

        return summary, keywords_str
    except Exception as e:
        logging.error(f'OpenAI API 오류: {str(e)}')
        return None, None

def add_to_notion(data):
    new_page = {
        '제목': {'title': [{'text': {'content': data['title']}}]},
        '내용': {'rich_text': [{'text': {'content': data['summary']}}]},
        'URL': {'url': data['url']},
        '키워드': {'rich_text': [{'text': {'content': data['keywords']}}]},
        '총 시간': {'rich_text': [{'text': {'content': data['duration']}}]},
        '등록 날짜': {'date': {'start': data['published_at']}}
    }
    try:
        response = notion.pages.create(parent={'database_id': database_id}, properties=new_page)
        logging.info(f'비디오가 노션에 추가되었습니다: {data["title"]}')
    except Exception as e:
        logging.error(f'Notion API 오류: {str(e)}')

def main():
    youtube = get_authenticated_service()
    keywords = [input("검색 키워드 : ")]
    # keywords = ['ai', '에듀테크']
    for keyword in keywords:
        try:
            search_response = youtube.search().list(
                q=keyword,
                type='video',
                part='id,snippet',
                maxResults=2,
                order='relevance'
            ).execute()

            videos = search_response.get('items', [])
            filtered_videos = filter_videos_by_similarity(videos, keyword)
            logging.info(f'{keyword} 키워드로 {len(filtered_videos)}개의 관련 비디오를 찾았습니다')

            for video in filtered_videos:
                video_id = video['id']['videoId']
                video_details = get_video_details(youtube, video_id)
                captions = get_video_captions(youtube, video_id)
                if video_details and captions and not is_video_already_added(video_details['title']):
                    summary, keywords_str = summarize_and_extract_keywords(captions)
                    if summary and keywords_str:
                        video_details.update({'summary': summary, 'keywords': keywords_str, 'url': f'https://www.youtube.com/watch?v={video_id}'})
                        add_to_notion(video_details)
                    else:
                        logging.warning(f'비디오 요약 실패: {video_details["title"]}')
                else:
                    logging.info(f'자막이 없으므로 비디오 설명을 요약에 사용합니다: {video_details["title"]}')
                    script = video_details.get('description', 'No description available')
                    summary, keywords_str = summarize_and_extract_keywords(script)
                    if summary and keywords_str:
                        video_details.update({'summary': summary, 'keywords': keywords_str, 'url': f'https://www.youtube.com/watch?v={video_id}'})
                        add_to_notion(video_details)
                    else:
                        logging.warning(f'비디오 요약 실패: {video_details["title"]}')
                    
            logging.info(f'{keyword} 키워드로 {len(filtered_videos)}개의 비디오 처리가 완료되었습니다')
        except Exception as e:
            logging.error(f'{keyword} 키워드 처리 중 오류 발생: {str(e)}')

if __name__ == '__main__':
    main()
