import re
import requests

def validate_youtube_url(url):
    """Validate if the URL is a valid YouTube channel URL"""
    youtube_patterns = [
        r'youtube\.com\/channel\/[a-zA-Z0-9_-]+',
        r'youtube\.com\/c\/[a-zA-Z0-9_-]+',
        r'youtube\.com\/user\/[a-zA-Z0-9_-]+',
        r'youtube\.com\/@[a-zA-Z0-9_.-]+',
        r'youtu\.be\/[a-zA-Z0-9_-]+'
    ]
    
    return any(re.search(pattern, url) for pattern in youtube_patterns)

def extract_channel_id(url):
    """Extract channel ID from various YouTube URL formats"""
    
    # Direct channel ID format
    channel_id_match = re.search(r'youtube\.com\/channel\/([a-zA-Z0-9_-]+)', url)
    if channel_id_match:
        return channel_id_match.group(1)
    
    # Handle @username format
    username_match = re.search(r'youtube\.com\/@([a-zA-Z0-9_.-]+)', url)
    if username_match:
        username = username_match.group(1)
        return get_channel_id_from_username(username)
    
    # Handle /c/ format
    custom_match = re.search(r'youtube\.com\/c\/([a-zA-Z0-9_-]+)', url)
    if custom_match:
        custom_name = custom_match.group(1)
        return get_channel_id_from_custom_name(custom_name)
    
    # Handle /user/ format
    user_match = re.search(r'youtube\.com\/user\/([a-zA-Z0-9_-]+)', url)
    if user_match:
        username = user_match.group(1)
        return get_channel_id_from_username(username)
    
    return None

def get_channel_id_from_username(username):
    """Get channel ID from username using YouTube API"""
    try:
        from googleapiclient.discovery import build
        import os
        
        api_key = os.getenv("YOUTUBE_API_KEY", "AIzaSyCKXIejz22RJjM2VDkCrKK80fms-jhcsos")
        youtube = build('youtube', 'v3', developerKey=api_key)
        
        # Try search API first
        search_request = youtube.search().list(
            part='snippet',
            q=username,
            type='channel',
            maxResults=1
        )
        search_response = search_request.execute()
        
        if search_response['items']:
            return search_response['items'][0]['snippet']['channelId']
        
        return None
        
    except Exception as e:
        print(f"Error getting channel ID from username: {e}")
        return None

def get_channel_id_from_custom_name(custom_name):
    """Get channel ID from custom name"""
    try:
        from googleapiclient.discovery import build
        import os
        
        api_key = os.getenv("YOUTUBE_API_KEY", "AIzaSyCKXIejz22RJjM2VDkCrKK80fms-jhcsos")
        youtube = build('youtube', 'v3', developerKey=api_key)
        
        # Try search API
        search_request = youtube.search().list(
            part='snippet',
            q=custom_name,
            type='channel',
            maxResults=1
        )
        search_response = search_request.execute()
        
        if search_response['items']:
            return search_response['items'][0]['snippet']['channelId']
        
        return None
        
    except Exception as e:
        print(f"Error getting channel ID from custom name: {e}")
        return None

def format_number(num):
    """Format large numbers with appropriate suffixes"""
    if num is None:
        return "0"
    
    num = float(num)
    
    if num >= 1_000_000_000:
        return f"{num / 1_000_000_000:.1f}B"
    elif num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.1f}K"
    else:
        return f"{int(num)}"

def calculate_engagement_rate(likes, comments, views):
    """Calculate engagement rate as percentage"""
    if views == 0:
        return 0
    return ((likes + comments) / views) * 100

def format_duration(duration_string):
    """Format ISO 8601 duration to readable format"""
    try:
        import isodate
        duration = isodate.parse_duration(duration_string)
        total_seconds = int(duration.total_seconds())
        
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        if hours > 0:
            return f"{hours}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes}:{seconds:02d}"
    except:
        return "N/A"
