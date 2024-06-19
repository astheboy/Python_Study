import os
import requests
from bs4 import BeautifulSoup
from googleapiclient.discovery import build
import openai
from notion_client import Client
import logging
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

notion_api_key = os.getenv("NOTION_API_KEY")
database_id = os.getenv("DATABASE_ID")
youtube_key = os.getenv("YOUTUBE_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

assert notion_api_key, "Environment variable NOTION_API_KEY is missing"
assert database_id, "Environment variable DATABASE_ID is missing"
assert youtube_key, "Environment variable YOUTUBE_API_KEY is missing"
assert openai_key, "Environment variable OPENAI_API_KEY is missing"

# Logging the loaded environment variables (avoid logging sensitive info in production)
logging.info(f"Loaded DATABASE_ID: {database_id}")

# Initialize Notion client
notion = Client(auth=notion_api_key)

# Get publishedAfter timestamp for filtering YouTube videos uploaded in the last day
one_day_ago = (datetime.utcnow() - timedelta(days=1)).isoformat("T") + "Z"

# Function to check if a video title already exists in the Notion database
def is_video_already_added(title):
    query = {
        "filter": {
            "property": "제목",
            "title": {
                "contains": title,
            }
        }
    }
    
    try:
        response = notion.databases.query(database_id=database_id, **query)
        return len(response["results"]) > 0
    except Exception as e:
        logging.error(f"Notion API error while checking for duplicate: {str(e)}")
        return False

# Step 3: Using the YouTube Data API to search videos
def search_videos(keyword):
    youtube = build('youtube', 'v3', developerKey=youtube_key)
    try:
        search_response = youtube.search().list(
            q=keyword,
            type='video',
            part='id,snippet',
            maxResults=1,
            publishedAfter=one_day_ago,  # Filtering videos published in the last day
        ).execute()
    except Exception as e:
        logging.error(f'YouTube API error: {str(e)}')
        return []

    videos = []
    for search_result in search_response.get('items', []):
        video_id = search_result['id']['videoId']
        video_title = search_result['snippet']['title']
        video_url = f'https://www.youtube.com/watch?v={video_id}'
        videos.append({'title': video_title, 'url': video_url})
    return videos

# Step 4: Implementing AI-powered summarization in Korean
def summarize_text_in_korean(text):
    openai.api_key = openai_key
    try:
        response = openai.ChatCompletion.create(
            model='gpt-4',
            messages=[
                {"role": "system", "content": "Please summarize the contents of this YouTube and present it in Korean."},
                {"role": "user", "content": text}
            ],
            max_tokens=1000,  # Set token limit to 1000
            temperature=0.7
        )
        summary = response.choices[0]['message']['content'].strip()
    except Exception as e:
        logging.error(f'OpenAI API error: {str(e)}')
        return None
        
    return summary

# Step 6: Creating a function to map data to Notion pages and add to the database
def add_to_notion(data, summary):
    new_page = {
        '제목': {
            'title': [{'text': {'content': data['title']}}]
        },
        '내용': {
            'rich_text': [{'text': {'content': summary}}]
        },
        'URL': {
            'url': data['url']
        }
    }
    
    try:
        response = notion.pages.create(parent={'database_id': database_id}, properties=new_page)
        logging.info(f'Added video to Notion: {data["title"]}')
    except Exception as e:
        logging.error(f'Notion API error: {str(e)}')

# Step 7: Implementing error handling and logging
logging.basicConfig(filename='scraper.log', level=logging.INFO)

def main():
    keywords = ['AI 에듀테크']
    for keyword in keywords:
        try:
            videos = search_videos(keyword)
            logging.info(f'Found {len(videos)} videos for keyword: {keyword}')
            
            for video in videos:
                if is_video_already_added(video['title']):
                    logging.info(f'Skipping duplicate video: {video["title"]}')
                    continue
                
                summary = summarize_text_in_korean(video['title'])
                if summary:
                    add_to_notion(video, summary)
                else:
                    logging.warning(f'Failed to summarize video: {video["title"]}')
                    
            logging.info(f'Successfully processed {len(videos)} videos for keyword: {keyword}')
        except Exception as e:
            logging.error(f'An error occurred for keyword {keyword}: {str(e)}')

if __name__ == '__main__':
    main()
