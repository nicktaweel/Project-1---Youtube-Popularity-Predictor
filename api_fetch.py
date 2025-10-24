from googleapiclient.discovery import build
import pandas as pd

def fetch_youtube_api_data(api_key, total_videos=3000, query="trending"):
    youtube = build('youtube', 'v3', developerKey=api_key)
    all_ids = []
    next_page = None

    # Collect video IDs
    while len(all_ids) < total_videos:
        response = youtube.search().list(
            q=query,
            type="video",
            part="id",
            maxResults=50,
            pageToken=next_page
        ).execute()

        ids = [item['id']['videoId'] for item in response['items']]
        all_ids.extend(ids)
        next_page = response.get('nextPageToken')
        if not next_page:
            break

    all_ids = list(dict.fromkeys(all_ids))[:total_videos]  # remove duplicates and limit

    # Fetch metadata in batches of 50
    all_data = []
    for i in range(0, len(all_ids), 50):
        response = youtube.videos().list(
            part='snippet,statistics,contentDetails',
            id=','.join(all_ids[i:i+50])
        ).execute()

        for item in response['items']:
            all_data.append({
                'video_id': item['id'],
                'title': item['snippet']['title'],
                'description': item['snippet']['description'],
                'tags': item['snippet'].get('tags', []),
                'category_id': item['snippet']['categoryId'],
                'publish_date': item['snippet']['publishedAt'],
                'views': int(item['statistics'].get('viewCount', 0)),
                'likes': int(item['statistics'].get('likeCount', 0)),
                'comments': int(item['statistics'].get('commentCount', 0)),
                'duration': item['contentDetails']['duration']
            })

    return pd.DataFrame(all_data)


