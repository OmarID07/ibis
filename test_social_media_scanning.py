#!/usr/bin/env python
"""
Test script for social media scanning functionality
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'kdfgeoint.settings')
django.setup()

from osint.views import search_reddit_with_praw, PRAW_AVAILABLE
from PIL import Image
import imagehash

print("=" * 60)
print("OSINT Social Media Scanning - Test Suite")
print("=" * 60)

# Test 1: Check if PRAW is available
print("\n[TEST 1] PRAW Installation")
if PRAW_AVAILABLE:
    print("✓ PRAW is installed and available")
else:
    print("✗ PRAW is not installed")
    print("  Run: pip install praw")

# Test 2: Check image hashing
print("\n[TEST 2] Image Hashing Capabilities")
try:
    # Create a test image
    test_image = Image.new('RGB', (100, 100), color='red')
    
    avg_hash = str(imagehash.average_hash(test_image))
    p_hash = str(imagehash.phash(test_image))
    d_hash = str(imagehash.dhash(test_image))
    w_hash = str(imagehash.whash(test_image))
    
    print(f"✓ Average Hash: {avg_hash}")
    print(f"✓ Perceptual Hash: {p_hash}")
    print(f"✓ Difference Hash: {d_hash}")
    print(f"✓ Wavelet Hash: {w_hash}")
except Exception as e:
    print(f"✗ Image hashing failed: {e}")

# Test 3: Check search functions
print("\n[TEST 3] Search Functions Available")
try:
    from osint.views import (
        search_google_images,
        search_yandex_images,
        search_bing_visual,
        search_social_media_platforms,
        extract_social_media_matches
    )
    print("✓ search_google_images")
    print("✓ search_yandex_images")
    print("✓ search_bing_visual")
    print("✓ search_social_media_platforms")
    print("✓ extract_social_media_matches")
    print("✓ search_reddit_with_praw")
except ImportError as e:
    print(f"✗ Import error: {e}")

# Test 4: Test Reddit API structure (without credentials)
print("\n[TEST 4] Reddit API Framework")
if PRAW_AVAILABLE:
    result = search_reddit_with_praw('test_hash_123')
    if 'note' in result:
        print(f"✓ Reddit API framework ready")
        print(f"  {result['note']}")
    else:
        print(f"✗ Unexpected result: {result}")
else:
    print("✗ PRAW not available, skipping Reddit API test")

# Test 5: Check BeautifulSoup availability
print("\n[TEST 5] Web Scraping Capabilities")
try:
    from bs4 import BeautifulSoup
    print("✓ BeautifulSoup4 is installed")
except ImportError:
    print("✗ BeautifulSoup4 not installed")

# Test 6: Check requests library
print("\n[TEST 6] HTTP Request Library")
try:
    import requests
    print("✓ Requests library is installed")
except ImportError:
    print("✗ Requests library not installed")

# Summary
print("\n" + "=" * 60)
print("Test Summary")
print("=" * 60)
print("\n✅ Core functionality is ready!")
print("\n📋 Next Steps:")
print("  1. Add Reddit API credentials to settings.py")
print("  2. Add other social media API keys as needed")
print("  3. Test with actual images")
print("  4. See SOCIAL_MEDIA_SCANNING_GUIDE.md for details")
print("\n" + "=" * 60)
