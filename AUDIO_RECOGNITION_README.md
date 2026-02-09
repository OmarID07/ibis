# Audio Recognition App - Shazam-like Music Identifier

## Overview
This Django app provides Shazam-like functionality to identify music playing in your environment. It captures audio, generates fingerprints, matches against a database, and searches multiple music platforms for track information.

## Features

### 🎵 Core Functionality
- **Real-time Audio Recording**: Record audio directly from your browser using the Web Audio API
- **Audio Fingerprinting**: Generate unique fingerprints from audio samples
- **Track Matching**: Match recorded audio against stored fingerprints in the database
- **Multi-Platform Search**: Search for tracks across:
  - YouTube
  - Spotify
  - Apple Music
  - SoundCloud

### 📊 Track Information
- **Comprehensive Metadata**:
  - Track title, artist, album
  - Genre, language, release date
  - Duration, tempo, key, mode
  - Energy and danceability scores
  - ISRC code
  - Popularity rating

- **Artist Information**:
  - Artist name and bio
  - Country and birth date
  - Musical genres
  - Profile image
  - Spotify ID

### 📜 User Features
- **Recognition History**: Track all your past audio recognitions
- **Favorites**: Save tracks you love for quick access
- **Search**: Search the track database by title or artist
- **Track Details**: View comprehensive information about any track

## Installation & Setup

### 1. Dependencies
The app is already installed in your Django project. For production use, consider installing:

```bash
pip install pyacoustid  # For Chromaprint fingerprinting
pip install pydub       # For audio processing
pip install requests    # For API calls
```

### 2. API Keys (Optional but Recommended)
For best results, obtain API keys from:

- **ACRCloud**: https://www.acrcloud.com/
- **AudD**: https://audd.io/
- **Spotify Web API**: https://developer.spotify.com/
- **YouTube Data API**: https://developers.google.com/youtube/v3

Add to your `settings.py`:
```python
# Audio Recognition API Keys
ACRCLOUD_ACCESS_KEY = 'your_key_here'
ACRCLOUD_ACCESS_SECRET = 'your_secret_here'
ACRCLOUD_HOST = 'your_host_here'

SPOTIFY_CLIENT_ID = 'your_client_id'
SPOTIFY_CLIENT_SECRET = 'your_client_secret'

YOUTUBE_API_KEY = 'your_api_key'
```

### 3. Database Migration
Already completed! The migrations have been applied.

### 4. URL Configuration
Already configured at `/audio/`

## Usage

### Access the App
Navigate to: `http://your-domain/audio/`

### Recognize Audio
1. Click the microphone button
2. Allow microphone access when prompted
3. The app will record for 10 seconds (or tap again to stop early)
4. Results will appear automatically showing:
   - Album artwork
   - Track and artist information
   - Links to streaming platforms
   - Artist biography

### Features Available
- **🎤 Record**: Tap the microphone to identify playing music
- **❤️ Favorite**: Save tracks you love
- **📜 History**: View all your past recognitions
- **🔍 Search**: Search the track database
- **🎵 Preview**: Listen to 30-second previews (if available)

## Models

### Artist
Stores artist/author information including bio, genres, and platform IDs.

### Track
Stores comprehensive track information with platform links and audio features.

### AudioFingerprint
Stores fingerprint hashes for audio recognition.

### RecognitionHistory
Tracks user recognition history with timestamps and locations.

### UserFavorite
Stores user's favorite tracks.

## API Endpoints

### POST `/audio/recognize/`
Recognize audio from uploaded file or recorded audio.

**Request**:
- `audio_file`: Audio file upload
- `audio_data`: Base64 encoded audio

**Response**:
```json
{
  "success": true,
  "track": {
    "id": 1,
    "title": "Song Title",
    "artist": "Artist Name",
    "album": "Album Name",
    "duration": "3:45",
    "genre": "Pop",
    "cover_art": "https://...",
    "preview_url": "https://..."
  },
  "artist": {
    "name": "Artist Name",
    "bio": "Artist biography...",
    "genres": "Pop, Rock",
    "image": "https://..."
  },
  "platforms": {
    "spotify": "https://...",
    "youtube": "https://...",
    "apple_music": "https://...",
    "soundcloud": "https://..."
  },
  "confidence": 0.95
}
```

### GET `/audio/track/<id>/`
View detailed track information.

### POST `/audio/favorite/<id>/`
Toggle track as favorite.

### GET `/audio/history/`
View recognition history.

### GET `/audio/favorites/`
View favorite tracks.

### GET `/audio/search/?q=query`
Search tracks by title or artist.

## How It Works

### Audio Fingerprinting
1. **Capture**: Audio is recorded from the microphone
2. **Process**: Audio is chunked and processed
3. **Fingerprint**: MD5 hashes are generated (simplified version)
4. **Match**: Hashes are compared against database
5. **Result**: Best matching track is returned

### External API Fallback
If no local match is found, the system can query external APIs:
- ACRCloud
- AudD
- Shazam API

### Platform Search
Once a track is identified, the system searches various platforms for links.

## Extending the App

### Improve Fingerprinting
For production use, replace the simplified fingerprinting with a proper solution:

```python
import chromaprint
import acoustid

def generate_audio_fingerprint(audio_data):
    # Use Chromaprint/AcoustID
    duration, fingerprint = acoustid.fingerprint_file(audio_file)
    return fingerprint
```

### Add More Platforms
Extend `search_platforms()` in `views.py` to include:
- Deezer
- Tidal
- Amazon Music
- Pandora

### Implement External APIs
Update `try_external_recognition()` with actual API implementations:

```python
def try_external_recognition(audio_data):
    # ACRCloud implementation
    result = acrcloud_recognize(audio_data)
    return result
```

## Admin Interface
Access the Django admin at `/admin/` to:
- Manage artists and tracks
- View recognition history
- Moderate user favorites
- Add fingerprints manually

## Security Considerations
- CSRF protection is enabled for all POST requests
- User authentication required for most features
- Audio files are stored securely in `media/recognition_samples/`
- Rate limiting recommended for API endpoints

## Performance Tips
- Index fingerprint_hash field for faster matching
- Use caching for frequently accessed tracks
- Implement background tasks for external API calls
- Consider using Celery for async processing

## Troubleshooting

### Microphone Not Working
- Check browser permissions
- Ensure HTTPS is used (required for getUserMedia)
- Verify browser compatibility

### No Matches Found
- Increase recording duration
- Check audio quality
- Ensure fingerprints are properly stored
- Consider using external APIs

### Slow Recognition
- Add database indexes
- Implement caching
- Use async processing
- Optimize fingerprint algorithm

## Future Enhancements
- [ ] Offline recognition capability
- [ ] Batch upload and recognition
- [ ] Social sharing features
- [ ] Playlist creation
- [ ] Music recommendations
- [ ] Integration with streaming services
- [ ] Mobile app support
- [ ] Advanced audio analysis
- [ ] Genre classification
- [ ] Similar track suggestions

## Credits
- Django Framework
- Web Audio API
- Font Awesome Icons
- Bootstrap UI Components

## License
Part of the KDF GEOINT platform.

## Support
For issues or questions, contact your system administrator.
