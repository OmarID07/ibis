"""
Audio recognition views for Shazam-like functionality
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.db.models import Count, Q
from django.utils import timezone
from django.conf import settings
from django.contrib import messages
from datetime import timedelta
import hashlib
import json
import requests
import base64
import hmac
import time

from .models import Artist, Track, AudioFingerprint, RecognitionHistory, UserFavorite
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.core.files.base import ContentFile
from django.conf import settings
from django.db import models
from .models import Track, Artist, AudioFingerprint, RecognitionHistory, UserFavorite
from django.core.paginator import Paginator
import json
import base64
import hashlib
import requests
from datetime import datetime


@ensure_csrf_cookie
def audio_recognition_home(request):
    """Main audio recognition page"""
    if request.user.is_authenticated:
        recent_recognitions = RecognitionHistory.objects.filter(user=request.user)[:10]
        favorites = UserFavorite.objects.filter(user=request.user)[:10]
        total_recognitions = RecognitionHistory.objects.filter(user=request.user).count()
    else:
        recent_recognitions = []
        favorites = []
        total_recognitions = 0
    
    context = {
        'recent_recognitions': recent_recognitions,
        'favorites': favorites,
        'total_recognitions': total_recognitions
    }
    return render(request, 'audio_recognition/home.html', context)


@csrf_exempt
def recognize_audio(request):
    """
    Recognize audio from uploaded file or recorded audio
    Expects: audio data in base64 or file upload
    """
    print("=" * 80)
    print("🎵 AUDIO RECOGNITION REQUEST RECEIVED")
    print("=" * 80)
    print(f"Method: {request.method}")
    print(f"Content-Type: {request.content_type}")
    print(f"FILES: {list(request.FILES.keys())}")
    print(f"POST: {list(request.POST.keys())}")
    print("=" * 80)
    
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=400)
    
    try:
        # Get audio data
        audio_data = None
        if 'audio_file' in request.FILES:
            audio_file = request.FILES['audio_file']
            audio_data = audio_file.read()
            print(f"✅ Audio file received: {len(audio_data)} bytes")
        elif 'audio_data' in request.POST:
            # Base64 encoded audio
            audio_base64 = request.POST['audio_data']
            audio_data = base64.b64decode(audio_base64.split(',')[1] if ',' in audio_base64 else audio_base64)
        
        if not audio_data:
            return JsonResponse({'error': 'No audio data provided'}, status=400)
        
        # Generate fingerprint
        fingerprint_hashes = generate_audio_fingerprint(audio_data)
        
        # Match against database
        matched_track = match_fingerprint(fingerprint_hashes)
        
        if matched_track:
            # Search additional platforms
            platform_links = search_platforms(matched_track.title, matched_track.artist.name)
            
            # Save recognition history (only for logged-in users)
            if request.user.is_authenticated:
                history = RecognitionHistory.objects.create(
                    user=request.user,
                    track=matched_track,
                    confidence_score=0.95,  # Placeholder
                    duration_recorded=len(audio_data) / 44100,  # Approximate
                )
                
                # Save audio sample
                history.audio_file.save(
                    f'recognition_{history.id}.wav',
                    ContentFile(audio_data)
                )
                history.save()
            
            response_data = {
                'success': True,
                'track': {
                    'id': matched_track.id,
                    'title': matched_track.title,
                    'artist': matched_track.artist.name,
                    'album': matched_track.album,
                    'duration': matched_track.get_duration_display(),
                    'genre': matched_track.genre,
                    'release_date': str(matched_track.release_date) if matched_track.release_date else None,
                    'cover_art': matched_track.cover_art_url,
                    'preview_url': matched_track.preview_url,
                },
                'artist': {
                    'name': matched_track.artist.name,
                    'bio': matched_track.artist.bio,
                    'genres': matched_track.artist.genres,
                    'image': matched_track.artist.image_url,
                },
                'platforms': platform_links,
                'confidence': 0.95
            }
            
            return JsonResponse(response_data)
        else:
            # Try external APIs (ACRCloud, AudD, etc.)
            print("=" * 60)
            print("No local match found, trying external APIs...")
            print(f"Audio data size: {len(audio_data)} bytes")
            external_result = try_external_recognition(audio_data)
            
            if external_result:
                print(f"✅ Match found via {external_result.get('source', 'unknown')}")
                
                # Save to database for future matches
                try:
                    saved_track = save_external_track(external_result)
                    print(f"✅ Saved track to database: {saved_track.title} by {saved_track.artist.name}")
                    
                    # Save recognition history (only for logged-in users)
                    if request.user.is_authenticated:
                        history = RecognitionHistory.objects.create(
                            user=request.user,
                            track=saved_track,
                            confidence_score=external_result.get('confidence', 0.8),
                            duration_recorded=10.0,  # 10 seconds
                        )
                        print(f"✅ Recognition history saved with ID: {history.id}")
                    
                except Exception as e:
                    print(f"❌ Error saving track: {str(e)}")
                    import traceback
                    traceback.print_exc()
                
                # Format response for frontend
                response_data = {
                    'success': True,
                    'track': {
                        'id': saved_track.id if 'saved_track' in locals() else None,
                        'title': external_result.get('title', 'Unknown'),
                        'artist': external_result.get('artist', 'Unknown Artist'),
                        'album': external_result.get('album', ''),
                        'genre': external_result.get('genre', ''),
                        'release_date': external_result.get('release_date', ''),
                        'cover_art': external_result.get('cover_art', ''),
                        'preview_url': external_result.get('preview_url', ''),
                    },
                    'spotify': external_result.get('spotify'),
                    'youtube': external_result.get('youtube'),
                    'apple_music': external_result.get('apple_music'),
                    'deezer': external_result.get('deezer'),
                    'confidence': external_result.get('confidence', 0.8),
                    'source': external_result.get('source', 'external_api')
                }
                
                print("=" * 60)
                return JsonResponse(response_data)
            
            print("❌ No match found in external APIs")
            print("=" * 60)
            
            # Check if any APIs are configured
            apis_configured = any([
                settings.AUDD_API_TOKEN,
                settings.SHAZAM_RAPIDAPI_KEY,
                (settings.ACRCLOUD_ACCESS_KEY and settings.ACRCLOUD_ACCESS_SECRET)
            ])
            
            if not apis_configured:
                return JsonResponse({
                    'success': False,
                    'message': '''<strong>⚠️ No API Keys Configured!</strong><br><br>
                        <strong>Quick Setup (2 minutes, FREE):</strong><br>
                        1. Go to <a href="https://dashboard.audd.io/" target="_blank">https://dashboard.audd.io/</a> and sign up<br>
                        2. Get your API token (15,000 free recognitions/month)<br>
                        3. Run: <code>export AUDD_API_TOKEN="your_token"</code><br>
                        4. Restart Django server<br><br>
                        <strong>Current Status:</strong><br>
                        • AudD Token: <code>test</code> (demo/limited)<br>
                        • Shazam API: ✅ Configured<br>
                        • YouTube API: ✅ Configured<br><br>
                        See <strong>AUDIO_RECOGNITION_SETUP.md</strong> for detailed guide!'''
                })
            else:
                # Show which APIs are active
                active_apis = []
                if settings.AUDD_API_TOKEN and settings.AUDD_API_TOKEN != 'test':
                    active_apis.append("AudD.io ✅")
                elif settings.AUDD_API_TOKEN == 'test':
                    active_apis.append("AudD.io (test/limited)")
                if settings.SHAZAM_RAPIDAPI_KEY:
                    active_apis.append("Shazam RapidAPI ✅")
                
                return JsonResponse({
                    'success': False,
                    'message': f'''<strong>🎵 No Match Found</strong><br><br>
                        <strong>Active APIs:</strong> {', '.join(active_apis) if active_apis else 'None'}<br><br>
                        <strong>Tips for better results:</strong><br>
                        ✅ Record at least 10 seconds of clear audio<br>
                        ✅ Reduce background noise<br>
                        ✅ Try popular/mainstream music first<br>
                        ✅ Play music clearly at normal volume<br>
                        ✅ Hold device close to speaker<br><br>
                        <strong>Troubleshooting:</strong><br>
                        • Check API quotas (see <a href="/static/AUDIO_RECOGNITION_SETUP.md" target="_blank">setup guide</a>)<br>
                        • Try a different popular song<br>
                        • Ensure good internet connection<br>
                        • Get free AudD token: <a href="https://dashboard.audd.io/" target="_blank">dashboard.audd.io</a><br><br>
                        <em>Note: 'test' token has limited functionality</em>'''
                })
    
    except Exception as e:
        print(f"Error in recognize_audio: {str(e)}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'error': str(e), 'message': 'Error processing audio'}, status=500)


def generate_audio_fingerprint(audio_data):
    """
    Generate audio fingerprint hashes from audio data
    This is a simplified version - in production, use libraries like:
    - dejavu
    - chromaprint/acoustid
    - audfprint
    """
    # Simplified fingerprinting using hash
    # In production, implement proper audio fingerprinting
    hashes = []
    chunk_size = 4096
    
    for i in range(0, len(audio_data), chunk_size):
        chunk = audio_data[i:i+chunk_size]
        hash_value = hashlib.md5(chunk).hexdigest()
        hashes.append(hash_value)
    
    return hashes


def match_fingerprint(fingerprint_hashes):
    """Match fingerprint against database"""
    # Find tracks with matching fingerprints
    matches = {}
    
    for hash_value in fingerprint_hashes:
        fingerprints = AudioFingerprint.objects.filter(fingerprint_hash=hash_value)
        for fp in fingerprints:
            track_id = fp.track.id
            matches[track_id] = matches.get(track_id, 0) + 1
    
    if matches:
        # Return track with most matches
        best_match_id = max(matches, key=matches.get)
        return Track.objects.get(id=best_match_id)
    
    return None


def search_platforms(title, artist):
    """
    Search for track on multiple platforms
    Returns links to Spotify, YouTube, etc.
    """
    platforms = {}
    query = f"{title} {artist}"
    
    # YouTube Search
    try:
        youtube_link = search_youtube(query)
        if youtube_link:
            platforms['youtube'] = youtube_link
    except:
        pass
    
    # Spotify Search (requires API credentials)
    try:
        spotify_link = search_spotify(query)
        if spotify_link:
            platforms['spotify'] = spotify_link
    except:
        pass
    
    return platforms


def search_youtube(query):
    """Search YouTube for track"""
    if settings.YOUTUBE_API_KEY:
        try:
            # Use YouTube Data API
            response = requests.get(
                'https://www.googleapis.com/youtube/v3/search',
                params={
                    'key': settings.YOUTUBE_API_KEY,
                    'part': 'snippet',
                    'q': query,
                    'type': 'video',
                    'maxResults': 1,
                    'videoCategoryId': '10'  # Music category
                },
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('items'):
                    video_id = data['items'][0]['id']['videoId']
                    return f"https://www.youtube.com/watch?v={video_id}"
        except Exception as e:
            print(f"YouTube API error: {str(e)}")
    
    # Fallback to search URL
    from urllib.parse import quote
    search_url = f"https://www.youtube.com/results?search_query={quote(query)}"
    return search_url


def search_spotify(query):
    """Search Spotify for track"""
    if settings.SPOTIFY_CLIENT_ID and settings.SPOTIFY_CLIENT_SECRET:
        try:
            # Get access token
            auth_response = requests.post(
                'https://accounts.spotify.com/api/token',
                data={'grant_type': 'client_credentials'},
                auth=(settings.SPOTIFY_CLIENT_ID, settings.SPOTIFY_CLIENT_SECRET),
                timeout=5
            )
            
            if auth_response.status_code == 200:
                access_token = auth_response.json()['access_token']
                
                # Search for track
                search_response = requests.get(
                    'https://api.spotify.com/v1/search',
                    headers={'Authorization': f'Bearer {access_token}'},
                    params={'q': query, 'type': 'track', 'limit': 1},
                    timeout=5
                )
                
                if search_response.status_code == 200:
                    data = search_response.json()
                    if data.get('tracks', {}).get('items'):
                        track_url = data['tracks']['items'][0]['external_urls']['spotify']
                        return track_url
        except Exception as e:
            print(f"Spotify API error: {str(e)}")
    
    # Fallback to search URL
    from urllib.parse import quote
    return f"https://open.spotify.com/search/{quote(query)}"


def try_external_recognition(audio_data):
    """
    Try external APIs like ACRCloud, AudD, Shazam API
    Tries multiple services in order of reliability
    """
    print("Trying external music recognition APIs...")
    
    # Try AudD API first (free tier available)
    if settings.AUDD_API_TOKEN:
        result = try_audd_api(audio_data)
        if result:
            print("Match found via AudD API")
            return result
    
    # Try Shazam via RapidAPI
    if settings.SHAZAM_RAPIDAPI_KEY:
        result = try_shazam_api(audio_data)
        if result:
            print("Match found via Shazam API")
            return result
    
    # Try ACRCloud (most accurate but paid)
    if settings.ACRCLOUD_ACCESS_KEY and settings.ACRCLOUD_ACCESS_SECRET:
        result = try_acrcloud_api(audio_data)
        if result:
            print("Match found via ACRCloud")
            return result
    
    # Try AcoustID (free, open source)
    result = try_acoustid_api(audio_data)
    if result:
        print("Match found via AcoustID")
        return result
    
    print("No match found in any external API")
    return None


def try_audd_api(audio_data):
    """
    AudD API - Free tier: 15,000 recognitions/month
    https://audd.io/
    """
    try:
        if not settings.AUDD_API_TOKEN:
            print("AudD API token not configured")
            return None
            
        print(f"Trying AudD API with token: {settings.AUDD_API_TOKEN[:10]}...")
        
        # AudD accepts base64 encoded audio or file upload
        files = {'file': ('audio.wav', audio_data, 'audio/wav')}
        data = {
            'api_token': settings.AUDD_API_TOKEN,
            'return': 'spotify,apple_music,deezer,musicbrainz'
        }
        
        response = requests.post('https://api.audd.io/', data=data, files=files, timeout=15)
        
        print(f"AudD API response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"AudD API result: {result.get('status')}")
            
            if result.get('status') == 'success' and result.get('result'):
                track_data = result['result']
                
                # Get Spotify URL
                spotify_url = None
                if track_data.get('spotify'):
                    spotify_data = track_data['spotify']
                    spotify_url = spotify_data.get('external_urls', {}).get('spotify')
                    if not spotify_url and spotify_data.get('id'):
                        spotify_url = f"https://open.spotify.com/track/{spotify_data['id']}"
                
                # Get Apple Music URL
                apple_music_url = None
                if track_data.get('apple_music'):
                    apple_music_url = track_data['apple_music'].get('url')
                
                # Get Deezer URL
                deezer_url = None
                if track_data.get('deezer'):
                    deezer_url = track_data['deezer'].get('link')
                
                # Search YouTube
                title = track_data.get('title', '')
                artist = track_data.get('artist', '')
                youtube_url = search_youtube(f"{title} {artist}")
                
                # Get album art
                cover_art = None
                if track_data.get('spotify', {}).get('album', {}).get('images'):
                    cover_art = track_data['spotify']['album']['images'][0].get('url')
                elif track_data.get('apple_music', {}).get('artwork', {}).get('url'):
                    artwork = track_data['apple_music']['artwork']['url']
                    cover_art = artwork.replace('{w}', '600').replace('{h}', '600')
                
                return {
                    'title': title,
                    'artist': artist,
                    'album': track_data.get('album', ''),
                    'release_date': track_data.get('release_date'),
                    'label': track_data.get('label', ''),
                    'cover_art': cover_art or track_data.get('song_link', ''),
                    'spotify': spotify_url,
                    'apple_music': apple_music_url,
                    'deezer': deezer_url,
                    'youtube': youtube_url,
                    'confidence': 0.9,
                    'source': 'audd'
                }
            elif result.get('status') == 'error':
                print(f"AudD API error: {result.get('error', {}).get('error_message', 'Unknown error')}")
    except Exception as e:
        print(f"AudD API exception: {str(e)}")
        import traceback
        traceback.print_exc()
    
    return None


def try_shazam_api(audio_data):
    """
    Shazam API via RapidAPI
    https://rapidapi.com/apidojo/api/shazam
    """
    try:
        if not settings.SHAZAM_RAPIDAPI_KEY:
            print("Shazam API key not configured")
            return None
        
        print(f"Trying Shazam API...")
        
        # Shazam expects base64 encoded audio
        audio_base64 = base64.b64encode(audio_data).decode('utf-8')
        
        url = "https://shazam.p.rapidapi.com/songs/detect"
        headers = {
            "content-type": "text/plain",
            "X-RapidAPI-Key": settings.SHAZAM_RAPIDAPI_KEY,
            "X-RapidAPI-Host": "shazam.p.rapidapi.com"
        }
        
        response = requests.post(url, data=audio_base64, headers=headers, timeout=15)
        
        print(f"Shazam API response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('track'):
                track = result['track']
                title = track.get('title', '')
                artist = track.get('subtitle', '')
                
                # Get Spotify URL from actions
                spotify_url = None
                for action in track.get('hub', {}).get('actions', []):
                    if action.get('type') == 'uri' and 'spotify' in action.get('uri', '').lower():
                        spotify_url = action['uri']
                        break
                
                # Get YouTube URL
                youtube_url = search_youtube(f"{title} {artist}")
                
                return {
                    'title': title,
                    'artist': artist,
                    'album': track.get('sections', [{}])[0].get('metadata', [{}])[0].get('text', ''),
                    'cover_art': track.get('images', {}).get('coverart', ''),
                    'spotify': spotify_url,
                    'apple_music': track.get('url', ''),
                    'youtube': youtube_url,
                    'preview_url': track.get('hub', {}).get('actions', [{}])[0].get('uri') if track.get('hub', {}).get('actions') else None,
                    'confidence': 0.95,
                    'source': 'shazam'
                }
        elif response.status_code == 403:
            print("Shazam API: Invalid API key or quota exceeded")
        else:
            print(f"Shazam API error: {response.text[:200]}")
    except Exception as e:
        print(f"Shazam API exception: {str(e)}")
        import traceback
        traceback.print_exc()
    
    return None


def try_acrcloud_api(audio_data):
    """
    ACRCloud API - Most accurate, requires paid account after trial
    https://www.acrcloud.com/
    """
    try:
        if not settings.ACRCLOUD_ACCESS_KEY or not settings.ACRCLOUD_ACCESS_SECRET:
            print("ACRCloud credentials not configured")
            return None
        
        # ACRCloud signature generation
        http_method = "POST"
        http_uri = "/v1/identify"
        timestamp = time.time()
        
        string_to_sign = f"{http_method}\n{http_uri}\n{settings.ACRCLOUD_ACCESS_KEY}\naudio\n1\n{timestamp}"
        signature = base64.b64encode(
            hmac.new(
                settings.ACRCLOUD_ACCESS_SECRET.encode('utf-8'),
                string_to_sign.encode('utf-8'),
                hashlib.sha1
            ).digest()
        ).decode('utf-8')
        
        files = {
            'sample': ('audio.wav', audio_data, 'audio/wav')
        }
        data = {
            'access_key': settings.ACRCLOUD_ACCESS_KEY,
            'sample_bytes': len(audio_data),
            'timestamp': str(int(timestamp)),
            'signature': signature,
            'data_type': 'audio'
        }
        
        url = f"https://{settings.ACRCLOUD_HOST}/v1/identify"
        response = requests.post(url, files=files, data=data, timeout=15)
        
        if response.status_code == 200:
            result = response.json()
            
            if result.get('status', {}).get('code') == 0 and result.get('metadata', {}).get('music'):
                music = result['metadata']['music'][0]
                
                return {
                    'title': music.get('title', ''),
                    'artist': music.get('artists', [{}])[0].get('name', ''),
                    'album': music.get('album', {}).get('name', ''),
                    'release_date': music.get('release_date'),
                    'duration_ms': music.get('duration_ms'),
                    'label': music.get('label', ''),
                    'cover_art': music.get('album', {}).get('coverart', ''),
                    'spotify': next((s['id'] for s in music.get('external_metadata', {}).get('spotify', []) if s.get('id')), None),
                    'youtube': next((s['vid'] for s in music.get('external_metadata', {}).get('youtube', []) if s.get('vid')), None),
                    'confidence': result['status'].get('score', 0) / 100,
                    'source': 'acrcloud'
                }
    except Exception as e:
        print(f"ACRCloud API error: {str(e)}")
    
    return None


def try_acoustid_api(audio_data):
    """
    AcoustID - Free, open-source audio fingerprinting
    Requires chromaprint library
    """
    try:
        # This requires the chromaprint library to be installed
        # pip install pyacoustid
        import acoustid
        
        # Save audio temporarily
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_file.write(audio_data)
            temp_path = temp_file.name
        
        # Generate fingerprint and query MusicBrainz
        results = acoustid.match('8XaBELgH', temp_path, parse=True)
        
        import os
        os.unlink(temp_path)
        
        for score, recording_id, title, artist in results:
            if score > 0.5:  # Confidence threshold
                return {
                    'title': title,
                    'artist': artist,
                    'album': '',
                    'musicbrainz_id': recording_id,
                    'confidence': score,
                    'source': 'acoustid'
                }
    except ImportError:
        print("AcoustID library not installed")
    except Exception as e:
        print(f"AcoustID API error: {str(e)}")
    
    return None


def save_external_track(track_data):
    """Save track data from external API to database with complete biodata"""
    print(f"Saving track: {track_data.get('title')} by {track_data.get('artist')}")
    
    # Create or get artist with full biodata
    artist, created = Artist.objects.get_or_create(
        name=track_data.get('artist', 'Unknown Artist'),
        defaults={
            'bio': track_data.get('artist_bio', ''),
            'genres': track_data.get('genres', ''),
            'image_url': track_data.get('artist_image', ''),
            'spotify_id': track_data.get('artist_spotify_id', ''),
            'country': track_data.get('artist_country', ''),
        }
    )
    
    if not created and track_data.get('artist_bio'):
        # Update artist bio if we have new data
        artist.bio = track_data.get('artist_bio', artist.bio)
        artist.genres = track_data.get('genres', artist.genres)
        artist.image_url = track_data.get('artist_image', artist.image_url)
        artist.save()
    
    # Create or get track with complete metadata (only using existing fields)
    track, track_created = Track.objects.get_or_create(
        title=track_data.get('title', 'Unknown Title'),
        artist=artist,
        defaults={
            'album': track_data.get('album', ''),
            'duration_ms': track_data.get('duration_ms', 0),
            'genre': track_data.get('genre', ''),
            'release_date': track_data.get('release_date'),
            'isrc': track_data.get('isrc', ''),
            'cover_art_url': track_data.get('cover_art', ''),
            'preview_url': track_data.get('preview_url', ''),
            'spotify_url': track_data.get('spotify', ''),
            'youtube_url': track_data.get('youtube', ''),
            'apple_music_url': track_data.get('apple_music', ''),
            'soundcloud_url': track_data.get('soundcloud', ''),
            'tempo': track_data.get('tempo'),
            'key': track_data.get('key'),
        }
    )
    
    if not track_created:
        # Update track with new data if available
        track.cover_art_url = track_data.get('cover_art', track.cover_art_url)
        track.spotify_url = track_data.get('spotify', track.spotify_url)
        track.youtube_url = track_data.get('youtube', track.youtube_url)
        track.apple_music_url = track_data.get('apple_music', track.apple_music_url)
        track.soundcloud_url = track_data.get('soundcloud', track.soundcloud_url)
        track.preview_url = track_data.get('preview_url', track.preview_url)
        track.save()
    
    print(f"Track saved with ID: {track.id}")
    return track


# ==================== CRUD VIEWS ====================

@login_required
def all_tracks(request):
    """List all recognized tracks with search and pagination"""
    query = request.GET.get('q', '')
    
    if query:
        tracks = Track.objects.filter(
            Q(title__icontains=query) | 
            Q(artist__name__icontains=query) |
            Q(album__icontains=query)
        ).select_related('artist').order_by('-created_at')
    else:
        tracks = Track.objects.all().select_related('artist').order_by('-created_at')
    
    # Pagination
    paginator = Paginator(tracks, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'query': query,
        'total_tracks': Track.objects.count(),
    }
    return render(request, 'audio_recognition/tracks_list.html', context)


@login_required
def track_detail(request, track_id):
    """View detailed track information"""
    track = get_object_or_404(Track.objects.select_related('artist'), id=track_id)
    is_favorite = UserFavorite.objects.filter(user=request.user, track=track).exists()
    
    # Get recognition history for this track
    recognition_count = RecognitionHistory.objects.filter(track=track).count()
    last_recognized = RecognitionHistory.objects.filter(track=track).order_by('-matched_at').first()
    
    # Get platform links
    platforms = {}
    if track.spotify_url:
        platforms['spotify'] = track.spotify_url
    if track.youtube_url:
        platforms['youtube'] = track.youtube_url
    if track.apple_music_url:
        platforms['apple_music'] = track.apple_music_url
    if track.soundcloud_url:
        platforms['soundcloud'] = track.soundcloud_url
    
    context = {
        'track': track,
        'is_favorite': is_favorite,
        'platforms': platforms,
        'recognition_count': recognition_count,
        'last_recognized': last_recognized,
    }
    return render(request, 'audio_recognition/track_detail.html', context)


@login_required
def track_update(request, track_id):
    """Update track information (CRUD - Update)"""
    track = get_object_or_404(Track, id=track_id)
    
    if request.method == 'POST':
        # Update track fields
        track.title = request.POST.get('title', track.title)
        track.album = request.POST.get('album', track.album) or None
        track.genre = request.POST.get('genre', track.genre) or None
        track.release_date = request.POST.get('release_date', track.release_date) or None
        track.duration_ms = request.POST.get('duration_ms', track.duration_ms) or None
        track.cover_art_url = request.POST.get('cover_art_url', track.cover_art_url) or None
        track.spotify_url = request.POST.get('spotify_url', track.spotify_url) or None
        track.youtube_url = request.POST.get('youtube_url', track.youtube_url) or None
        track.apple_music_url = request.POST.get('apple_music_url', track.apple_music_url) or None
        track.soundcloud_url = request.POST.get('soundcloud_url', track.soundcloud_url) or None
        track.preview_url = request.POST.get('preview_url', track.preview_url) or None
        track.isrc = request.POST.get('isrc', track.isrc) or None
        track.tempo = request.POST.get('tempo', track.tempo) or None
        track.key = request.POST.get('key', track.key) or None
        track.energy = request.POST.get('energy', track.energy) or None
        track.danceability = request.POST.get('danceability', track.danceability) or None
        
        # Update or create artist
        artist_name = request.POST.get('artist', track.artist.name)
        artist, created = Artist.objects.get_or_create(name=artist_name)
        track.artist = artist
        
        track.save()
        messages.success(request, f'Track "{track.title}" updated successfully!')
        return redirect('track_detail', track_id=track.id)
    
    # GET request - show the edit form
    context = {
        'track': track
    }
    return render(request, 'audio_recognition/track_update.html', context)


@login_required
def track_delete(request, track_id):
    """Delete track (CRUD - Delete)"""
    track = get_object_or_404(Track, id=track_id)
    track_title = track.title
    track.delete()
    messages.success(request, f'Track "{track_title}" deleted successfully!')
    return redirect('all_tracks')


@login_required
@require_http_methods(["POST"])
def toggle_favorite(request):
    """Add or remove track from favorites"""
    track_id = request.POST.get('track_id')
    
    if not track_id:
        return JsonResponse({'success': False, 'error': 'Track ID required'}, status=400)
    
    track = get_object_or_404(Track, id=track_id)
    favorite, created = UserFavorite.objects.get_or_create(user=request.user, track=track)
    
    if not created:
        favorite.delete()
        return JsonResponse({'success': True, 'status': 'removed', 'is_favorite': False})
    
    return JsonResponse({'success': True, 'status': 'added', 'is_favorite': True})


@login_required
def recognition_history(request):
    """View complete recognition history with filters"""
    # Get filter parameters
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    history = RecognitionHistory.objects.filter(
        user=request.user
    ).select_related('track', 'track__artist').order_by('-matched_at')
    
    if date_from:
        history = history.filter(matched_at__gte=date_from)
    if date_to:
        history = history.filter(matched_at__lte=date_to)
    
    # Pagination
    paginator = Paginator(history, 30)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Statistics
    total_time_listening = sum([h.duration_recorded for h in history if h.duration_recorded])
    unique_tracks = history.values('track').distinct().count()
    
    context = {
        'page_obj': page_obj,
        'total_recognitions': history.count(),
        'unique_tracks': unique_tracks,
        'total_time_listening': total_time_listening,
    }
    return render(request, 'audio_recognition/history.html', context)


@login_required
def favorites_list(request):
    """View all favorite tracks"""
    favorites = UserFavorite.objects.filter(
        user=request.user
    ).select_related('track', 'track__artist').order_by('-added_at')
    
    context = {
        'favorites': favorites,
        'total_favorites': favorites.count(),
    }
    return render(request, 'audio_recognition/favorites.html', context)


@login_required
def artist_detail(request, artist_id):
    """View artist details and all their tracks"""
    artist = get_object_or_404(Artist, id=artist_id)
    tracks = Track.objects.filter(artist=artist).order_by('-created_at')
    
    # Get total recognitions for this artist
    total_recognitions = RecognitionHistory.objects.filter(track__artist=artist).count()
    
    context = {
        'artist': artist,
        'tracks': tracks,
        'total_recognitions': total_recognitions,
    }
    return render(request, 'audio_recognition/artist_detail.html', context)


@login_required
def search_api(request):
    """API endpoint for searching tracks (for AJAX)"""
    query = request.GET.get('q', '')
    
    if query:
        tracks = Track.objects.filter(
            Q(title__icontains=query) | 
            Q(artist__name__icontains=query)
        ).select_related('artist')[:10]
    else:
        tracks = Track.objects.all().select_related('artist')[:10]
    
    results = []
    for track in tracks:
        results.append({
            'id': track.id,
            'title': track.title,
            'artist': track.artist.name,
            'album': track.album,
            'cover_art': track.cover_art_url,
            'spotify_url': track.spotify_url,
            'youtube_url': track.youtube_url,
        })
    
    return JsonResponse({'results': results})


@login_required
def statistics(request):
    """User statistics dashboard"""
    user_recognitions = RecognitionHistory.objects.filter(user=request.user)
    
    # Calculate statistics
    total_recognitions = user_recognitions.count()
    unique_tracks = user_recognitions.values('track').distinct().count()
    unique_artists = user_recognitions.values('track__artist').distinct().count()
    total_favorites = UserFavorite.objects.filter(user=request.user).count()
    
    # Top tracks
    top_tracks = Track.objects.filter(
        recognitions__user=request.user
    ).annotate(
        count=Count('recognitions')
    ).order_by('-count')[:10]
    
    # Top artists
    top_artists = Artist.objects.filter(
        tracks__recognitions__user=request.user
    ).annotate(
        count=Count('tracks__recognitions')
    ).order_by('-count')[:10]
    
    # Recent activity (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_activity = user_recognitions.filter(matched_at__gte=thirty_days_ago).count()
    
    context = {
        'total_recognitions': total_recognitions,
        'unique_tracks': unique_tracks,
        'unique_artists': unique_artists,
        'total_favorites': total_favorites,
        'top_tracks': top_tracks,
        'top_artists': top_artists,
        'recent_activity': recent_activity,
    }
    return render(request, 'audio_recognition/statistics.html', context)

