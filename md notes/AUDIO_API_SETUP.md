# Audio Recognition API Setup Guide

This guide will help you set up external music recognition APIs to make the app work like Shazam.

## Quick Start (Free Options)

### 1. **AudD API** (Recommended - FREE)
- **Free Tier**: 15,000 recognitions/month
- **Accuracy**: Very good for popular music
- **Setup**:
  1. Go to https://audd.io/
  2. Sign up for free account
  3. Get your API token from dashboard
  4. Add to your environment:
     ```bash
     export AUDD_API_TOKEN="your_token_here"
     ```

### 2. **AcoustID** (Completely FREE)
- **Free Tier**: Unlimited
- **Accuracy**: Good, uses MusicBrainz database
- **Setup**:
  - Already installed with `pyacoustid`
  - Uses public AcoustID service
  - No API key needed!

## Premium Options (Better Accuracy)

### 3. **Shazam API** (via RapidAPI)
- **Free Tier**: 500 requests/month
- **Accuracy**: Excellent (same as Shazam app)
- **Setup**:
  1. Go to https://rapidapi.com/apidojo/api/shazam
  2. Subscribe to free plan
  3. Get your RapidAPI key
  4. Add to environment:
     ```bash
     export SHAZAM_RAPIDAPI_KEY="your_rapidapi_key"
     ```

### 4. **ACRCloud** (Most Accurate)
- **Free Trial**: 7 days free, then $0.0004/recognition
- **Accuracy**: Industry standard (99%+ for popular music)
- **Setup**:
  1. Go to https://www.acrcloud.com/
  2. Sign up and create project
  3. Get Access Key, Access Secret, and Host
  4. Add to environment:
     ```bash
     export ACRCLOUD_ACCESS_KEY="your_access_key"
     export ACRCLOUD_ACCESS_SECRET="your_secret"
     export ACRCLOUD_HOST="identify-eu-west-1.acrcloud.com"
     ```

## Platform APIs (For Enhanced Features)

### Spotify API
- Get metadata, album art, play previews
- **Setup**:
  1. Go to https://developer.spotify.com/dashboard
  2. Create an app
  3. Get Client ID and Secret
  4. Add to environment:
     ```bash
     export SPOTIFY_CLIENT_ID="your_client_id"
     export SPOTIFY_CLIENT_SECRET="your_client_secret"
     ```

### YouTube Data API
- Search for music videos
- **Setup**:
  1. Go to https://console.cloud.google.com/
  2. Create project and enable YouTube Data API v3
  3. Create API key
  4. Add to environment:
     ```bash
     export YOUTUBE_API_KEY="your_api_key"
     ```

## Setting Environment Variables

### Linux/Mac (Permanent):
Add to `~/.bashrc` or `~/.zshrc`:
```bash
export AUDD_API_TOKEN="your_token"
export SHAZAM_RAPIDAPI_KEY="your_key"
# ... other keys
```

Then reload:
```bash
source ~/.bashrc  # or source ~/.zshrc
```

### Linux/Mac (Temporary):
```bash
export AUDD_API_TOKEN="your_token"
python manage.py runserver
```

### Using .env file (Recommended):
1. Install python-dotenv:
   ```bash
   pip install python-dotenv
   ```

2. Create `.env` file in project root:
   ```env
   AUDD_API_TOKEN=your_token_here
   SHAZAM_RAPIDAPI_KEY=your_key_here
   ACRCLOUD_ACCESS_KEY=your_key
   ACRCLOUD_ACCESS_SECRET=your_secret
   ACRCLOUD_HOST=identify-eu-west-1.acrcloud.com
   SPOTIFY_CLIENT_ID=your_id
   SPOTIFY_CLIENT_SECRET=your_secret
   YOUTUBE_API_KEY=your_key
   ```

3. Update `settings.py`:
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

## How It Works

The app tries recognition services in this order:
1. **Local Database** - Fastest, instant results
2. **AudD API** - Free tier, good accuracy
3. **Shazam API** - Very accurate
4. **ACRCloud** - Most accurate (if configured)
5. **AcoustID** - Free fallback

When a match is found:
- Song details are saved to local database
- Future recognitions are instant from local cache
- Links to Spotify, YouTube, Apple Music provided
- Album art, artist info, genres displayed

## Testing

Start the Django server:
```bash
python manage.py runserver
```

1. Go to Audio Recognition page
2. Click microphone button
3. Play any popular song near your computer
4. Click stop after 5-10 seconds
5. Check console for API calls:
   ```
   Trying external music recognition APIs...
   Match found via AudD API
   ```

## Recommended Setup (100% Free)

For best results without paying:
1. **AudD API** - Primary recognition (15k/month free)
2. **AcoustID** - Fallback (unlimited free)
3. **Spotify API** - Enhanced metadata (free)

This gives you professional-grade music recognition completely free!

## Troubleshooting

### "No API keys configured"
- Set at least one API key in environment variables
- Restart Django server after setting variables

### "Connection timeout"
- Check internet connection
- Try different API (some may be down)

### "API limit exceeded"
- AudD: Wait until next month or upgrade
- Shazam: Upgrade RapidAPI plan
- Use AcoustID as unlimited fallback

### Low accuracy
- Record at least 5-10 seconds of clear audio
- Reduce background noise
- Try ACRCloud for best accuracy

## Cost Comparison

| Service | Free Tier | Accuracy | Best For |
|---------|-----------|----------|----------|
| AudD | 15k/month | 90% | General use |
| AcoustID | Unlimited | 75% | Indie/obscure music |
| Shazam | 500/month | 95% | Popular music |
| ACRCloud | 7 days trial | 99% | Professional use |

## Next Steps

1. Sign up for AudD API (takes 2 minutes)
2. Set AUDD_API_TOKEN environment variable
3. Restart server
4. Test with any popular song
5. Watch it recognize like magic! 🎵✨
