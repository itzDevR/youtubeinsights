import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
from youtube_analyzer import YouTubeAnalyzer
from utils import extract_channel_id, format_number, validate_youtube_url

# Page configuration
st.set_page_config(
    page_title="YouTube Channel Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize YouTube analyzer
@st.cache_resource
def get_youtube_analyzer():
    api_key = os.getenv("YOUTUBE_API_KEY", "AIzaSyCKXIejz22RJjM2VDkCrKK80fms-jhcsos")
    return YouTubeAnalyzer(api_key)

def main():
    st.title("📊 YouTube Channel Analyzer")
    st.markdown("Analyze YouTube channels and export data to CSV using the YouTube Data API")
    
    analyzer = get_youtube_analyzer()
    
    # Sidebar for input
    with st.sidebar:
        st.header("Channel Input")
        channel_url = st.text_input(
            "Enter YouTube Channel URL:",
            placeholder="https://youtube.com/@channelname or https://youtube.com/channel/UC..."
        )
        
        analyze_button = st.button("🔍 Analyze Channel", type="primary")
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("This tool analyzes YouTube channels and provides comprehensive statistics including:")
        st.markdown("- Channel information")
        st.markdown("- Recent video performance")
        st.markdown("- Engagement metrics")
        st.markdown("- Export to CSV")
    
    if analyze_button and channel_url:
        if not validate_youtube_url(channel_url):
            st.error("❌ Please enter a valid YouTube channel URL")
            return
        
        channel_id = extract_channel_id(channel_url)
        if not channel_id:
            st.error("❌ Could not extract channel ID from the URL")
            return
        
        with st.spinner("🔄 Analyzing channel..."):
            try:
                # Get channel information
                channel_info = analyzer.get_channel_info(channel_id)
                if not channel_info:
                    st.error("❌ Channel not found or API error occurred")
                    return
                
                # Get recent videos
                videos_data = analyzer.get_recent_videos(channel_id, max_results=50)
                
                # Display channel information
                display_channel_info(channel_info)
                
                if videos_data:
                    # Display video analytics
                    display_video_analytics(videos_data)
                    
                    # Prepare data for CSV export
                    csv_data = prepare_csv_data(channel_info, videos_data)
                    
                    # Download button for CSV
                    csv_string = csv_data.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Analysis as CSV",
                        data=csv_string,
                        file_name=f"{channel_info['title']}_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        type="primary"
                    )
                else:
                    st.warning("⚠️ No recent videos found for this channel")
                    
            except Exception as e:
                st.error(f"❌ Error analyzing channel: {str(e)}")

def display_channel_info(channel_info):
    st.header("📺 Channel Information")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Subscribers",
            format_number(channel_info.get('subscriber_count', 0)),
            help="Total number of subscribers"
        )
    
    with col2:
        st.metric(
            "Total Videos",
            format_number(channel_info.get('video_count', 0)),
            help="Total number of videos uploaded"
        )
    
    with col3:
        st.metric(
            "Total Views",
            format_number(channel_info.get('view_count', 0)),
            help="Total views across all videos"
        )
    
    with col4:
        st.metric(
            "Channel Age",
            f"{channel_info.get('days_since_creation', 0)} days",
            help="Days since channel creation"
        )
    
    # Channel details
    with st.expander("📋 Channel Details", expanded=True):
        col1, col2 = st.columns([1, 2])
        
        with col1:
            if channel_info.get('thumbnail_url'):
                st.image(channel_info['thumbnail_url'], width=200)
        
        with col2:
            st.write(f"**Channel Name:** {channel_info.get('title', 'N/A')}")
            st.write(f"**Channel ID:** {channel_info.get('channel_id', 'N/A')}")
            st.write(f"**Created:** {channel_info.get('created_date', 'N/A')}")
            st.write(f"**Country:** {channel_info.get('country', 'N/A')}")
            
            if channel_info.get('description'):
                st.write("**Description:**")
                st.write(channel_info['description'][:500] + "..." if len(channel_info['description']) > 500 else channel_info['description'])

def display_video_analytics(videos_data):
    st.header("🎥 Video Analytics")
    
    df = pd.DataFrame(videos_data)
    
    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_views = df['view_count'].mean()
        st.metric("Avg Views", format_number(avg_views))
    
    with col2:
        avg_likes = df['like_count'].mean()
        st.metric("Avg Likes", format_number(avg_likes))
    
    with col3:
        avg_comments = df['comment_count'].mean()
        st.metric("Avg Comments", format_number(avg_comments))
    
    with col4:
        avg_engagement = ((df['like_count'] + df['comment_count']) / df['view_count'] * 100).mean()
        st.metric("Avg Engagement", f"{avg_engagement:.2f}%")
    
    # Charts
    tab1, tab2, tab3 = st.tabs(["📊 Performance Charts", "📈 Trends", "📋 Video Details"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            # Views distribution
            fig_views = px.histogram(
                df, 
                x='view_count', 
                title='Views Distribution',
                labels={'view_count': 'Views', 'count': 'Number of Videos'}
            )
            st.plotly_chart(fig_views, use_container_width=True)
        
        with col2:
            # Engagement rate
            df['engagement_rate'] = (df['like_count'] + df['comment_count']) / df['view_count'] * 100
            fig_engagement = px.scatter(
                df, 
                x='view_count', 
                y='engagement_rate',
                title='Views vs Engagement Rate',
                labels={'view_count': 'Views', 'engagement_rate': 'Engagement Rate (%)'}
            )
            st.plotly_chart(fig_engagement, use_container_width=True)
    
    with tab2:
        # Convert published_at to datetime
        df['published_date'] = pd.to_datetime(df['published_at'])
        df_sorted = df.sort_values('published_date')
        
        # Views over time
        fig_timeline = px.line(
            df_sorted, 
            x='published_date', 
            y='view_count',
            title='Views Over Time',
            labels={'published_date': 'Published Date', 'view_count': 'Views'}
        )
        st.plotly_chart(fig_timeline, use_container_width=True)
        
        # Performance metrics over time
        fig_metrics = go.Figure()
        fig_metrics.add_trace(go.Scatter(x=df_sorted['published_date'], y=df_sorted['view_count'], name='Views', yaxis='y'))
        fig_metrics.add_trace(go.Scatter(x=df_sorted['published_date'], y=df_sorted['like_count'], name='Likes', yaxis='y2'))
        fig_metrics.add_trace(go.Scatter(x=df_sorted['published_date'], y=df_sorted['comment_count'], name='Comments', yaxis='y2'))
        
        fig_metrics.update_layout(
            title='Performance Metrics Over Time',
            xaxis_title='Published Date',
            yaxis=dict(title='Views', side='left'),
            yaxis2=dict(title='Likes/Comments', side='right', overlaying='y'),
            legend=dict(x=0, y=1)
        )
        st.plotly_chart(fig_metrics, use_container_width=True)
    
    with tab3:
        # Video details table
        display_df = df[['title', 'view_count', 'like_count', 'comment_count', 'published_at']].copy()
        display_df['published_at'] = pd.to_datetime(display_df['published_at']).dt.strftime('%Y-%m-%d %H:%M')
        display_df['view_count'] = display_df['view_count'].apply(lambda x: format_number(x))
        display_df['like_count'] = display_df['like_count'].apply(lambda x: format_number(x))
        display_df['comment_count'] = display_df['comment_count'].apply(lambda x: format_number(x))
        
        display_df.columns = ['Title', 'Views', 'Likes', 'Comments', 'Published']
        
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

def prepare_csv_data(channel_info, videos_data):
    """Prepare comprehensive data for CSV export"""
    
    # Channel summary
    channel_summary = {
        'Channel Name': [channel_info.get('title', 'N/A')],
        'Channel ID': [channel_info.get('channel_id', 'N/A')],
        'Subscribers': [channel_info.get('subscriber_count', 0)],
        'Total Videos': [channel_info.get('video_count', 0)],
        'Total Views': [channel_info.get('view_count', 0)],
        'Created Date': [channel_info.get('created_date', 'N/A')],
        'Country': [channel_info.get('country', 'N/A')],
        'Description': [channel_info.get('description', 'N/A')]
    }
    
    # Videos data
    videos_df = pd.DataFrame(videos_data)
    
    # Calculate additional metrics
    if not videos_df.empty:
        videos_df['engagement_rate'] = (videos_df['like_count'] + videos_df['comment_count']) / videos_df['view_count'] * 100
        videos_df['like_ratio'] = videos_df['like_count'] / videos_df['view_count'] * 100
        videos_df['comment_ratio'] = videos_df['comment_count'] / videos_df['view_count'] * 100
    
    # Combine data
    channel_df = pd.DataFrame(channel_summary)
    
    # Add separator rows
    separator_df = pd.DataFrame([[''] * len(channel_df.columns)], columns=channel_df.columns)
    header_df = pd.DataFrame([['=== VIDEO DETAILS ==='] + [''] * (len(channel_df.columns) - 1)], columns=channel_df.columns)
    
    # Combine all data
    if not videos_df.empty:
        # Ensure videos_df has same columns as channel_df for concatenation
        videos_export = videos_df[['title', 'video_id', 'view_count', 'like_count', 'comment_count', 
                                  'engagement_rate', 'like_ratio', 'comment_ratio', 'duration', 'published_at']]
        
        # Add empty columns to match channel_df structure
        while len(videos_export.columns) < len(channel_df.columns):
            videos_export[f'empty_{len(videos_export.columns)}'] = ''
        
        # Rename columns to match
        videos_export.columns = channel_df.columns[:len(videos_export.columns)]
        
        combined_df = pd.concat([channel_df, separator_df, header_df, videos_export], ignore_index=True)
    else:
        combined_df = channel_df
    
    return combined_df

if __name__ == "__main__":
    main()
