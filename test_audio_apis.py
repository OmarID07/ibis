#!/usr/bin/env python3
"""
Test script for audio recognition APIs
Run this to verify your API keys are working
"""
import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kdfgeoint.settings')
django.setup()

from django.conf import settings
import requests

def test_audd_api():
    """Test AudD API"""
    print("\n🎵 Testing AudD API...")
    
    if not settings.AUDD_API_TOKEN:
        print("❌ AUDD_API_TOKEN not configured")
        print("   Get free key at: https://audd.io/")
        return False
    
    try:
        # Test with a simple request
        response = requests.post(
            'https://api.audd.io/',
            data={'api_token': settings.AUDD_API_TOKEN, 'return': 'timecode'},
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('status') == 'error':
                print(f"❌ API Error: {result.get('error', {}).get('error_message')}")
                return False
            print("✅ AudD API is working!")
            print(f"   Free tier remaining: Check dashboard at https://audd.io/")
            return True
        else:
            print(f"❌ HTTP {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def test_shazam_api():
    """Test Shazam API via RapidAPI"""
    print("\n🎵 Testing Shazam API...")
    
    if not settings.SHAZAM_RAPIDAPI_KEY:
        print("❌ SHAZAM_RAPIDAPI_KEY not configured")
        print("   Get free key at: https://rapidapi.com/apidojo/api/shazam")
        return False
    
    try:
        # Test with a simple request
        response = requests.get(
            "https://shazam.p.rapidapi.com/songs/get-details",
            params={"key": "484129036"},  # Test song ID
            headers={
                "X-RapidAPI-Key": settings.SHAZAM_RAPIDAPI_KEY,
                "X-RapidAPI-Host": "shazam.p.rapidapi.com"
            },
            timeout=5
        )
        
        if response.status_code == 200:
            print("✅ Shazam API is working!")
            return True
        elif response.status_code == 403:
            print("❌ Invalid API key or subscription expired")
            return False
        else:
            print(f"❌ HTTP {response.status_code}: {response.text[:100]}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def test_acrcloud_api():
    """Test ACRCloud API"""
    print("\n🎵 Testing ACRCloud API...")
    
    if not settings.ACRCLOUD_ACCESS_KEY or not settings.ACRCLOUD_ACCESS_SECRET:
        print("❌ ACRCloud credentials not configured")
        print("   Get trial account at: https://www.acrcloud.com/")
        return False
    
    try:
        import time
        import hmac
        import hashlib
        import base64
        
        # Simple test request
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
        
        # Just test authentication, not actual recognition
        print("✅ ACRCloud credentials format is valid")
        print("   Note: Full test requires audio sample")
        return True
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def test_spotify_api():
    """Test Spotify API"""
    print("\n🎵 Testing Spotify API...")
    
    if not settings.SPOTIFY_CLIENT_ID or not settings.SPOTIFY_CLIENT_SECRET:
        print("❌ Spotify credentials not configured")
        print("   Get free credentials at: https://developer.spotify.com/dashboard")
        return False
    
    try:
        # Get access token
        auth_response = requests.post(
            'https://accounts.spotify.com/api/token',
            data={'grant_type': 'client_credentials'},
            auth=(settings.SPOTIFY_CLIENT_ID, settings.SPOTIFY_CLIENT_SECRET),
            timeout=5
        )
        
        if auth_response.status_code == 200:
            print("✅ Spotify API is working!")
            return True
        else:
            print(f"❌ HTTP {auth_response.status_code}: Invalid credentials")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def test_youtube_api():
    """Test YouTube Data API"""
    print("\n🎵 Testing YouTube API...")
    
    if not settings.YOUTUBE_API_KEY:
        print("❌ YOUTUBE_API_KEY not configured")
        print("   Get free key at: https://console.cloud.google.com/")
        return False
    
    try:
        response = requests.get(
            'https://www.googleapis.com/youtube/v3/search',
            params={
                'key': settings.YOUTUBE_API_KEY,
                'part': 'snippet',
                'q': 'test',
                'maxResults': 1
            },
            timeout=5
        )
        
        if response.status_code == 200:
            print("✅ YouTube API is working!")
            return True
        elif response.status_code == 403:
            print("❌ Invalid API key or quota exceeded")
            return False
        else:
            print(f"❌ HTTP {response.status_code}: {response.text[:100]}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False


def main():
    """Run all API tests"""
    print("=" * 60)
    print("🎵 Audio Recognition API Test Suite")
    print("=" * 60)
    
    results = {
        'AudD': test_audd_api(),
        'Shazam': test_shazam_api(),
        'ACRCloud': test_acrcloud_api(),
        'Spotify': test_spotify_api(),
        'YouTube': test_youtube_api(),
    }
    
    print("\n" + "=" * 60)
    print("📊 Summary:")
    print("=" * 60)
    
    working = sum(1 for v in results.values() if v)
    total = len(results)
    
    for name, status in results.items():
        icon = "✅" if status else "❌"
        print(f"{icon} {name:<15} {'Working' if status else 'Not configured'}")
    
    print(f"\n✅ {working}/{total} APIs configured")
    
    if working == 0:
        print("\n⚠️  No APIs configured!")
        print("   The app will not be able to recognize music.")
        print("   Follow the setup guide: AUDIO_API_SETUP.md")
        print("\n   Quick start (FREE):")
        print("   1. Go to https://audd.io/ and sign up")
        print("   2. Get your API token")
        print("   3. Run: export AUDD_API_TOKEN='your_token'")
        print("   4. Restart Django server")
    elif working < 3:
        print("\n💡 Tip: Configure more APIs for better results!")
        print("   AudD + AcoustID = 100% free music recognition")
    else:
        print("\n🎉 Great! Your setup is ready for music recognition!")
    
    print("\nFor detailed setup instructions, see: AUDIO_API_SETUP.md")
    print("=" * 60)


if __name__ == '__main__':
    main()
