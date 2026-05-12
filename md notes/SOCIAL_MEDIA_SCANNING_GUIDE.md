# Social Media Scanning Implementation Guide

This guide explains how to implement actual social media scanning for the OSINT Photo Analysis system, similar to commercial tools like Social Catfish.

## Overview

The photo analysis system now includes comprehensive strategies for searching images across 8 major social media platforms:
- Facebook
- Instagram  
- Twitter/X
- Pinterest
- LinkedIn
- TikTok
- Reddit
- YouTube

## Current Implementation Status

### ✅ Implemented
- **Image Hashing**: Multiple hash algorithms (average, perceptual, difference, wavelet)
- **Search Engine Integration**: Google Images, Yandex, Bing Visual Search
- **Platform Strategies**: Detailed search methods for each platform
- **Reddit API Integration**: Working PRAW implementation (requires API keys)
- **Web Scraping Framework**: BeautifulSoup4 for parsing search results

### 🔄 Partially Implemented
- **Reddit Scanning**: Code is ready, needs API credentials
- **Search Engine Scraping**: Basic framework, may be blocked by anti-bot measures

### 📋 Requires API Keys
- Facebook/Instagram
- Twitter/X
- Pinterest
- LinkedIn
- TikTok

## How It Works

### 1. Image Signature Generation

When an image is uploaded, the system generates multiple "fingerprints":

```python
'average_hash': str(imagehash.average_hash(image))      # Basic similarity
'perceptual_hash': str(imagehash.phash(image))          # Robust to resizing
'difference_hash': str(imagehash.dhash(image))          # Gradient-based
'wavelet_hash': str(imagehash.whash(image))             # Frequency analysis
'color_histogram': cv2.calcHist(...)                     # Color signature
```

These hashes allow you to:
- Find exact duplicates
- Find similar images (even if cropped/resized)
- Compare millions of images quickly

### 2. Search Strategies

Each platform has multiple search strategies:

**Example: Reddit**
1. **Direct Image Search**: Search Reddit posts, download images, compare hashes
2. **KarmaDecay**: Use KarmaDecay.com for Reddit-specific reverse search
3. **Subreddit Analysis**: Target specific subreddits based on image content

### 3. Similarity Matching

Images are compared using **Hamming Distance**:
- Distance 0-5: Nearly identical (95-100% similar)
- Distance 5-10: Very similar (85-95% similar)
- Distance 10-15: Somewhat similar (70-85% similar)
- Distance >15: Different images

## Setting Up API Access

### Reddit API (Working Example)

1. **Create Reddit App**:
   - Go to https://www.reddit.com/prefs/apps
   - Click "Create App" or "Create Another App"
   - Choose "script" type
   - Fill in name and redirect URI (can be http://localhost:8000)

2. **Get Credentials**:
   - `client_id`: Under "personal use script"
   - `client_secret`: The "secret" field
   - `user_agent`: Your app name

3. **Add to Django settings.py**:
```python
# Reddit API Credentials
REDDIT_CLIENT_ID = 'your_client_id_here'
REDDIT_CLIENT_SECRET = 'your_client_secret_here'
REDDIT_USER_AGENT = 'OSINT Photo Analyzer v1.0'
```

4. **Update views.py**:
Replace lines with YOUR_CLIENT_ID:
```python
reddit = praw.Reddit(
    client_id=settings.REDDIT_CLIENT_ID,
    client_secret=settings.REDDIT_CLIENT_SECRET,
    user_agent=settings.REDDIT_USER_AGENT
)
```

5. **Usage Example**:
```python
from osint.views import search_reddit_with_praw

results = search_reddit_with_praw(
    image_hash='a1b2c3d4e5f6...',
    search_keywords='landscape mountain',
    subreddits=['EarthPorn', 'pics', 'photographs'],
    time_filter='year',
    limit=100
)

# Results will contain:
# - Matching Reddit posts
# - Similarity scores
# - Post metadata (author, score, date)
# - Direct links to posts
```

### Instagram Graph API

1. **Requirements**:
   - Facebook Developer Account
   - Instagram Business or Creator Account
   - Facebook App with Instagram Graph API access

2. **Setup Steps**:
```bash
# Install Facebook SDK
pip install facebook-sdk
```

3. **Add to settings.py**:
```python
INSTAGRAM_ACCESS_TOKEN = 'your_access_token'
INSTAGRAM_BUSINESS_ACCOUNT_ID = 'your_account_id'
```

4. **Implementation**:
```python
import facebook

def search_instagram_hashtag(hashtag, image_hash):
    graph = facebook.GraphAPI(access_token=settings.INSTAGRAM_ACCESS_TOKEN)
    
    # Search hashtag
    posts = graph.get_object(f'ig_hashtag_search?q={hashtag}')
    
    # Get media for hashtag
    media = graph.get_object(f'{hashtag_id}/recent_media')
    
    # Download and compare images
    matches = []
    for post in media['data']:
        # Download image
        # Compare hash
        # Add to matches if similar
    
    return matches
```

### Twitter API v2

1. **Apply for Developer Account**:
   - Visit https://developer.twitter.com/
   - Apply for Essential or Elevated access
   - Create a Project and App

2. **Get API Keys**:
   - API Key (Consumer Key)
   - API Secret Key (Consumer Secret)
   - Bearer Token

3. **Install Tweepy**:
```bash
pip install tweepy
```

4. **Add to settings.py**:
```python
TWITTER_BEARER_TOKEN = 'your_bearer_token'
```

5. **Implementation**:
```python
import tweepy

client = tweepy.Client(bearer_token=settings.TWITTER_BEARER_TOKEN)

def search_twitter_images(keywords, image_hash):
    # Search tweets with images
    query = f'{keywords} has:images'
    tweets = client.search_recent_tweets(
        query=query,
        max_results=100,
        expansions=['attachments.media_keys'],
        media_fields=['url', 'preview_image_url']
    )
    
    matches = []
    for tweet in tweets.data:
        # Download images from tweet
        # Compare with hash
        # Add matches
    
    return matches
```

### Facebook Graph API

1. **Create Facebook App**:
   - Go to https://developers.facebook.com/
   - Create new app
   - Add Facebook Login product

2. **Get Access Token**:
   - Use Graph API Explorer
   - Grant necessary permissions
   - Generate long-lived token

3. **Permissions Needed**:
   - `pages_read_engagement`
   - `pages_read_user_content`
   - `pages_show_list`

4. **Implementation**:
```python
def search_facebook_pages(keywords, image_hash):
    url = f'https://graph.facebook.com/v18.0/search'
    params = {
        'q': keywords,
        'type': 'page',
        'fields': 'id,name,picture',
        'access_token': settings.FACEBOOK_ACCESS_TOKEN
    }
    
    response = requests.get(url, params=params)
    # Process and compare images
```

### Pinterest API

1. **Create Pinterest App**:
   - Go to https://developers.pinterest.com/
   - Create app
   - Get API credentials

2. **Implementation**:
```python
def search_pinterest_pins(keywords, image_hash):
    headers = {
        'Authorization': f'Bearer {settings.PINTEREST_ACCESS_TOKEN}'
    }
    
    url = 'https://api.pinterest.com/v5/search/pins'
    params = {'query': keywords}
    
    response = requests.get(url, headers=headers, params=params)
    # Compare image hashes
```

## Web Scraping (No API Required)

For platforms without API access, you can use web scraping:

### Google Images (Advanced)

```python
from selenium import webdriver
from selenium.webdriver.common.by import By

def scrape_google_images(image_path):
    driver = webdriver.Chrome()
    
    # Upload image
    driver.get('https://www.google.com/imghp')
    camera_button = driver.find_element(By.CSS_SELECTOR, 'div[aria-label="Search by image"]')
    camera_button.click()
    
    # Upload and get results
    upload_button = driver.find_element(By.CSS_SELECTOR, 'input[type="file"]')
    upload_button.send_keys(image_path)
    
    # Wait and extract results
    time.sleep(3)
    results = driver.find_elements(By.CSS_SELECTOR, 'div.g')
    
    matches = []
    for result in results:
        # Extract URLs and metadata
        pass
    
    driver.quit()
    return matches
```

**Note**: Google actively blocks automated searches. Use with caution and implement:
- Random delays
- User-agent rotation
- Proxy rotation
- CAPTCHA solving

### Instagram (Scraping - Use Carefully)

```python
def scrape_instagram_hashtag(hashtag):
    """
    WARNING: Instagram blocks automated access
    Use official API instead
    """
    url = f'https://www.instagram.com/explore/tags/{hashtag}/'
    headers = {
        'User-Agent': 'Mozilla/5.0...',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Extract image URLs from JSON in page
    scripts = soup.find_all('script')
    for script in scripts:
        if 'window._sharedData' in script.text:
            # Parse JSON and extract images
            pass
```

## Rate Limiting and Best Practices

### API Rate Limits

- **Reddit**: 60 requests per minute
- **Twitter**: 300 requests per 15 minutes (Basic)
- **Instagram**: 200 calls per hour
- **Pinterest**: 1000 calls per hour

### Implementation Tips

1. **Use Caching**:
```python
from django.core.cache import cache

def get_or_scrape(url, cache_time=3600):
    cached = cache.get(url)
    if cached:
        return cached
    
    data = scrape_url(url)
    cache.set(url, data, cache_time)
    return data
```

2. **Implement Retry Logic**:
```python
import time
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

def requests_retry_session():
    session = requests.Session()
    retry = Retry(
        total=5,
        backoff_factor=0.3,
        status_forcelist=[500, 502, 503, 504]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session
```

3. **Use Celery for Async Tasks**:
```python
from celery import shared_task

@shared_task
def scan_social_media_async(photo_id, platforms):
    analysis = PhotoAnalysis.objects.get(id=photo_id)
    
    for platform in platforms:
        if platform == 'reddit':
            results = search_reddit_with_praw(...)
        elif platform == 'twitter':
            results = search_twitter_images(...)
        # etc.
    
    analysis.save()
```

## Testing the System

### 1. Test Reddit Scraper

```python
python manage.py shell

from osint.views import search_reddit_with_praw
from PIL import Image
import imagehash

# Load an image
img = Image.open('path/to/image.jpg')
img_hash = str(imagehash.phash(img))

# Search Reddit
results = search_reddit_with_praw(
    image_hash=img_hash,
    search_keywords='cat',
    subreddits=['cats', 'aww'],
    limit=50
)

print(f"Found {results['total_found']} matches")
for match in results['matches'][:5]:
    print(f"- {match['title']}: {match['similarity']}% similar")
```

### 2. Test Image Hashing

```python
from PIL import Image
import imagehash

img1 = Image.open('original.jpg')
img2 = Image.open('modified.jpg')

hash1 = imagehash.phash(img1)
hash2 = imagehash.phash(img2)

distance = hash1 - hash2
similarity = max(0, 100 - (distance * 7))

print(f"Hamming distance: {distance}")
print(f"Similarity: {similarity}%")
```

## Deployment Considerations

### 1. Environment Variables

Never commit API keys! Use environment variables:

```bash
# .env file
REDDIT_CLIENT_ID=your_id_here
REDDIT_CLIENT_SECRET=your_secret_here
TWITTER_BEARER_TOKEN=your_token_here
# etc.
```

```python
# settings.py
import os
from dotenv import load_dotenv

load_dotenv()

REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID')
REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET')
```

### 2. Database Indexing

For large-scale image matching, index the hashes:

```python
# models.py
class PhotoAnalysis(models.Model):
    image_hash = models.CharField(max_length=64, db_index=True)
    perceptual_hash = models.CharField(max_length=64, db_index=True)
```

### 3. Use Background Workers

```bash
# Install Celery and Redis
pip install celery redis

# Start Celery worker
celery -A kdfgeoint worker -l info
```

## Legal and Ethical Considerations

⚠️ **Important**: Always respect:

1. **Terms of Service**: Check each platform's TOS before scraping
2. **Rate Limits**: Don't overwhelm servers
3. **Privacy**: Don't harvest personal data
4. **Copyright**: Respect image ownership
5. **Robots.txt**: Honor crawling restrictions

### Recommended Approach

1. **Use Official APIs** whenever possible
2. **Scraping as last resort** with proper delays
3. **Cache results** to minimize requests
4. **Be transparent** about what you're doing
5. **Provide opt-out** mechanisms

## Troubleshooting

### Common Issues

**Issue**: "PRAW not available"
```bash
pip install praw
```

**Issue**: "Reddit API authentication failed"
- Check client_id and client_secret
- Verify user_agent string
- Ensure app type is "script"

**Issue**: "Too many requests"
- Implement rate limiting
- Add delays between requests
- Use caching

**Issue**: "Google blocks automated search"
- Use Selenium with Chrome/Firefox
- Implement CAPTCHA solving
- Use residential proxies
- Consider using SerpAPI (paid service)

## Next Steps

1. **Add API credentials** for platforms you want to search
2. **Test with sample images** to verify functionality
3. **Implement caching** to improve performance
4. **Add Celery** for background processing
5. **Build result visualization** for matches found
6. **Implement similarity threshold** configuration
7. **Add batch processing** for multiple images

## Support and Resources

- **Reddit API**: https://www.reddit.com/dev/api/
- **Instagram Graph API**: https://developers.facebook.com/docs/instagram-api
- **Twitter API**: https://developer.twitter.com/en/docs
- **Pinterest API**: https://developers.pinterest.com/
- **PRAW Documentation**: https://praw.readthedocs.io/
- **ImageHash Library**: https://github.com/JohannesBuchner/imagehash

## Contact

For questions or issues, refer to the Django admin panel or check the application logs.
