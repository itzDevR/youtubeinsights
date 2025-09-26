import os
from googleapiclient.discovery import build
from datetime import datetime, timezone
import isodate

class YouTubeAnalyzer:
    def __init__(self, api_key):
        self.api_key = api_key
        self.youtube = build('youtube', 'v3', developerKey=api_key)
    
    def get_channel_info(self, channel_id):
        """Get detailed channel information"""
        try:
            request = self.youtube.channels().list(
                part='snippet,statistics,contentDetails',
                id=channel_id
            )
            response = request.execute()
            
            if not response['items']:
                return None
            
            channel = response['items'][0]
            snippet = channel['snippet']
            statistics = channel['statistics']
            
            # Calculate days since creation
            created_date = datetime.fromisoformat(snippet['publishedAt'].replace('Z', '+00:00'))
            days_since_creation = (datetime.now(timezone.utc) - created_date).days
            
            return {
                'channel_id': channel_id,
                'title': snippet.get('title', 'N/A'),
                'description': snippet.get('description', ''),
                'thumbnail_url': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
                'created_date': created_date.strftime('%Y-%m-%d'),
                'country': snippet.get('country', 'N/A'),
                'subscriber_count': int(statistics.get('subscriberCount', 0)),
                'video_count': int(statistics.get('videoCount', 0)),
                'view_count': int(statistics.get('viewCount', 0)),
                'days_since_creation': days_since_creation
            }
            
        except Exception as e:
            print(f"Error getting channel info: {e}")
            return None
    
    def get_recent_videos(self, channel_id, max_results=50):
        """Get recent videos from the channel"""
        try:
            # First, get the uploads playlist ID
            channel_request = self.youtube.channels().list(
                part='contentDetails',
                id=channel_id
            )
            channel_response = channel_request.execute()
            
            if not channel_response['items']:
                return []
            
            uploads_playlist_id = channel_response['items'][0]['contentDetails']['relatedPlaylists']['uploads']
            
            # Get video IDs from the uploads playlist
            playlist_request = self.youtube.playlistItems().list(
                part='snippet',
                playlistId=uploads_playlist_id,
                maxResults=max_results
            )
            playlist_response = playlist_request.execute()
            
            video_ids = [item['snippet']['resourceId']['videoId'] for item in playlist_response['items']]
            
            if not video_ids:
                return []
            
            # Get detailed video statistics
            videos_request = self.youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=','.join(video_ids)
            )
            videos_response = videos_request.execute()
            
            videos_data = []
            for video in videos_response['items']:
                snippet = video['snippet']
                statistics = video['statistics']
                content_details = video['contentDetails']
                
                # Parse duration
                duration = content_details.get('duration', 'PT0S')
                try:
                    parsed_duration = isodate.parse_duration(duration)
                    duration_seconds = int(parsed_duration.total_seconds())
                    duration_formatted = f"{duration_seconds // 60}:{duration_seconds % 60:02d}"
                except:
                    duration_formatted = "N/A"
                
                video_data = {
                    'video_id': video['id'],
                    'title': snippet.get('title', 'N/A'),
                    'description': snippet.get('description', ''),
                    'published_at': snippet.get('publishedAt', ''),
                    'view_count': int(statistics.get('viewCount', 0)),
                    'like_count': int(statistics.get('likeCount', 0)),
                    'comment_count': int(statistics.get('commentCount', 0)),
                    'duration': duration_formatted,
                    'thumbnail_url': snippet.get('thumbnails', {}).get('high', {}).get('url', '')
                }
                videos_data.append(video_data)
            
            return videos_data
            
        except Exception as e:
            print(f"Error getting recent videos: {e}")
            return []
    
    def get_video_details(self, video_id):
        """Get detailed information for a specific video"""
        try:
            request = self.youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=video_id
            )
            response = request.execute()
            
            if not response['items']:
                return None
            
            video = response['items'][0]
            snippet = video['snippet']
            statistics = video['statistics']
            content_details = video['contentDetails']
            
            return {
                'video_id': video_id,
                'title': snippet.get('title', 'N/A'),
                'description': snippet.get('description', ''),
                'published_at': snippet.get('publishedAt', ''),
                'view_count': int(statistics.get('viewCount', 0)),
                'like_count': int(statistics.get('likeCount', 0)),
                'comment_count': int(statistics.get('commentCount', 0)),
                'duration': content_details.get('duration', 'N/A'),
                'thumbnail_url': snippet.get('thumbnails', {}).get('high', {}).get('url', '')
            }
            
        except Exception as e:
            print(f"Error getting video details: {e}")
            return None
