# YouTube Channel Analyzer

## Overview

This is a YouTube Channel Analyzer application built with Streamlit that provides comprehensive analytics for YouTube channels. The application allows users to input YouTube channel URLs, analyzes channel performance using the YouTube Data API, and provides detailed statistics including subscriber counts, video performance metrics, engagement data, and CSV export functionality. The tool is designed to help content creators, marketers, and researchers understand YouTube channel performance through an intuitive web interface.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Streamlit Web Framework**: Uses Streamlit for the web interface, providing an interactive dashboard with sidebar navigation and real-time data visualization
- **Plotly Visualization**: Integrates Plotly Express and Graph Objects for creating interactive charts and data visualizations
- **Responsive Layout**: Wide layout configuration with expandable sidebar for optimal user experience

### Backend Architecture
- **Modular Design**: Three main modules:
  - `app.py`: Main application entry point and UI logic
  - `youtube_analyzer.py`: Core YouTube API integration and data processing
  - `utils.py`: Utility functions for URL validation and data formatting
- **YouTube Data API Integration**: Uses Google's YouTube Data API v3 for fetching channel statistics, video data, and performance metrics
- **Caching Strategy**: Implements Streamlit's `@st.cache_resource` decorator for efficient API client initialization

### Data Processing
- **URL Pattern Recognition**: Supports multiple YouTube URL formats including channel IDs, usernames (@handle), custom URLs (/c/), and legacy user URLs
- **Data Transformation**: Processes raw YouTube API responses into structured data suitable for visualization and export
- **CSV Export Functionality**: Enables users to export analyzed data for further processing

### Error Handling
- **URL Validation**: Comprehensive regex-based validation for various YouTube URL formats
- **API Error Management**: Graceful handling of YouTube API errors and rate limiting
- **User Feedback**: Clear error messages and status indicators in the UI

## External Dependencies

### APIs and Services
- **YouTube Data API v3**: Primary data source for channel statistics, video metadata, and performance metrics
- **Google API Client Library**: Python client for interacting with Google's APIs (`googleapiclient`)

### Python Libraries
- **Streamlit**: Web application framework for the user interface
- **Pandas**: Data manipulation and analysis for processing YouTube data
- **Plotly**: Interactive visualization library for charts and graphs
- **isodate**: ISO 8601 date/time parsing for YouTube API timestamps
- **Requests**: HTTP library for additional web requests (utility functions)

### Environment Configuration
- **API Key Management**: Uses environment variables for YouTube API key storage with fallback default
- **Streamlit Configuration**: Page configuration for title, icon, and layout settings