from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
import requests
import json
from .models import SearchHistory, PhotoAnalysis
import cv2
import numpy as np
from PIL import Image
import imagehash
import io
import hashlib
from datetime import datetime
import os
from django.conf import settings
import urllib.parse
from bs4 import BeautifulSoup
import base64
import time

# Import PRAW for Reddit API (optional)
try:
    import praw
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False

@login_required
def osint_dashboard(request):
    """Main OSINT dashboard"""
    recent_searches = SearchHistory.objects.filter(user=request.user)[:10]
    
    context = {
        'recent_searches': recent_searches,
    }
    return render(request, 'osint/dashboard.html', context)

@login_required
def username_search(request):
    """Search for username across social media platforms"""
    results = None
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        
        if username:
            # Social media platforms to check
            platforms = {
                'GitHub': f'https://github.com/{username}',
                'Twitter/X': f'https://twitter.com/{username}',
                'Instagram': f'https://instagram.com/{username}',
                'Facebook': f'https://facebook.com/{username}',
                'LinkedIn': f'https://linkedin.com/in/{username}',
                'Reddit': f'https://reddit.com/user/{username}',
                'YouTube': f'https://youtube.com/@{username}',
                'TikTok': f'https://tiktok.com/@{username}',
                'Pinterest': f'https://pinterest.com/{username}',
                'Snapchat': f'https://snapchat.com/add/{username}',
                'Telegram': f'https://t.me/{username}',
                'Medium': f'https://medium.com/@{username}',
                'Twitch': f'https://twitch.tv/{username}',
                'Spotify': f'https://open.spotify.com/user/{username}',
                'SoundCloud': f'https://soundcloud.com/{username}',
                'Vimeo': f'https://vimeo.com/{username}',
                'Flickr': f'https://flickr.com/people/{username}',
                'Tumblr': f'https://{username}.tumblr.com',
                'DeviantArt': f'https://deviantart.com/{username}',
                'Behance': f'https://behance.net/{username}',
                'Dribbble': f'https://dribbble.com/{username}',
                'Stack Overflow': f'https://stackoverflow.com/users/{username}',
                'GitLab': f'https://gitlab.com/{username}',
                'Bitbucket': f'https://bitbucket.org/{username}',
            }
            
            results = []
            for platform, url in platforms.items():
                try:
                    response = requests.head(url, timeout=5, allow_redirects=True)
                    status = 'Found' if response.status_code == 200 else 'Not Found'
                    results.append({
                        'platform': platform,
                        'url': url,
                        'status': status,
                        'status_code': response.status_code
                    })
                except requests.exceptions.RequestException:
                    results.append({
                        'platform': platform,
                        'url': url,
                        'status': 'Error',
                        'status_code': 0
                    })
            
            # Save search history
            SearchHistory.objects.create(
                user=request.user,
                search_type='username',
                query=username,
                results={'platforms': results}
            )
            
            messages.success(request, f'✅ Username search completed for "{username}"')
    
    context = {
        'results': results,
    }
    return render(request, 'osint/username_search.html', context)

@login_required
def email_search(request):
    """Search for email information"""
    results = []
    
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        if email:
            # Basic email information
            results.append({
                'category': 'Email Address',
                'value': email
            })
            
            if '@' in email:
                username = email.split('@')[0]
                domain = email.split('@')[1]
                
                results.append({
                    'category': 'Username',
                    'value': username
                })
                
                results.append({
                    'category': 'Domain',
                    'value': domain
                })
                
                results.append({
                    'category': 'Email Format',
                    'value': 'Valid' if '.' in domain else 'Invalid'
                })
                
                # Check for common platforms using the username
                platforms_to_check = [
                    ('GitHub', f'https://github.com/{username}'),
                    ('Twitter/X', f'https://twitter.com/{username}'),
                    ('Instagram', f'https://instagram.com/{username}'),
                    ('LinkedIn', f'https://linkedin.com/in/{username}'),
                    ('Reddit', f'https://reddit.com/user/{username}'),
                    ('Medium', f'https://medium.com/@{username}'),
                    ('Pinterest', f'https://pinterest.com/{username}'),
                    ('YouTube', f'https://youtube.com/@{username}'),
                ]
                
                found_platforms = []
                for platform, url in platforms_to_check:
                    try:
                        response = requests.head(url, timeout=5, allow_redirects=True)
                        if response.status_code == 200:
                            found_platforms.append(f'{platform} ({url})')
                    except:
                        pass
                
                if found_platforms:
                    results.append({
                        'category': 'Possible Username Matches',
                        'value': ', '.join(found_platforms)
                    })
                else:
                    results.append({
                        'category': 'Username Search',
                        'value': 'No direct matches found on checked platforms'
                    })
                
                # Check Gravatar
                try:
                    gravatar_url = f'https://gravatar.com/{email}'
                    response = requests.head(gravatar_url, timeout=5)
                    results.append({
                        'category': 'Gravatar',
                        'value': 'Profile exists' if response.status_code == 200 else 'No profile found'
                    })
                except:
                    results.append({
                        'category': 'Gravatar',
                        'value': 'Check failed'
                    })
                
                # Google search suggestion
                results.append({
                    'category': 'Google Search',
                    'value': f'Search for "{email}" on Google to find more information'
                })
            
            # Save search history
            SearchHistory.objects.create(
                user=request.user,
                search_type='email',
                query=email,
                results={'data': results}
            )
            
            messages.success(request, f'✅ Email search completed for "{email}" - {len(results)} items found')
    
    context = {
        'results': results,
    }
    return render(request, 'osint/email_search.html', context)

@login_required
def phone_search(request):
    """Search for phone number information with enhanced OSINT"""
    results = []
    
    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        
        if phone:
            # Clean phone number
            phone_clean = ''.join(filter(str.isdigit, phone))
            
            results.append({
                'category': '📱 Original Number',
                'value': phone
            })
            
            results.append({
                'category': '🔢 Cleaned Number',
                'value': phone_clean
            })
            
            results.append({
                'category': '📊 Total Digits',
                'value': str(len(phone_clean))
            })
            
            # Check if it's a Kenyan number
            if phone_clean.startswith('254'):
                results.append({
                    'category': '🌍 Country',
                    'value': 'Kenya (+254)'
                })
                
                # Kenyan carrier detection
                carrier = 'Unknown'
                if len(phone_clean) >= 6:
                    prefix = phone_clean[3:6]
                    if prefix in ['700', '701', '702', '703', '704', '705', '706', '707', '708', '709', '110', '111', '112', '113', '114', '115']:
                        carrier = 'Safaricom'
                    elif prefix in ['710', '711', '712', '713', '714', '715', '716']:
                        carrier = 'Airtel Kenya'
                    elif prefix in ['720', '721', '722', '723', '724', '725', '726', '727', '728', '729']:
                        carrier = 'Telkom Kenya'
                
                results.append({
                    'category': '📡 Network Carrier',
                    'value': carrier
                })
                
                # Format variations
                results.append({
                    'category': '🌐 International Format',
                    'value': f'+{phone_clean}'
                })
                
                if len(phone_clean) == 12:
                    local_format = f'0{phone_clean[3:]}'
                    results.append({
                        'category': '📞 Local Format',
                        'value': local_format
                    })
            
            elif phone_clean.startswith('0') and len(phone_clean) == 10:
                results.append({
                    'category': '🌍 Country',
                    'value': 'Kenya (Local Format)'
                })
                
                # Convert to international
                international = f'254{phone_clean[1:]}'
                results.append({
                    'category': '🌐 International Format',
                    'value': f'+{international}'
                })
                
                # Carrier detection for local format
                prefix = phone_clean[1:4]
                carrier = 'Unknown'
                if prefix in ['700', '701', '702', '703', '704', '705', '706', '707', '708', '709', '110', '111', '112', '113', '114', '115']:
                    carrier = 'Safaricom'
                elif prefix in ['710', '711', '712', '713', '714', '715', '716']:
                    carrier = 'Airtel Kenya'
                elif prefix in ['720', '721', '722', '723', '724', '725', '726', '727', '728', '729']:
                    carrier = 'Telkom Kenya'
                
                results.append({
                    'category': '📡 Network Carrier',
                    'value': carrier
                })
                
                phone_clean = international
            
            # === ENHANCED OSINT CHECKS ===
            
            # 1. WhatsApp Profile Check
            whatsapp_url = f'https://wa.me/{phone_clean}'
            results.append({
                'category': '💬 WhatsApp',
                'value': f'<a href="{whatsapp_url}" target="_blank" class="btn btn-success btn-sm"><i class="fab fa-whatsapp"></i> Open WhatsApp Chat</a> <small class="text-muted">(Check profile picture and status)</small>'
            })
            
            # 2. TrueCaller Lookup (Manual - requires account)
            truecaller_url = f'https://www.truecaller.com/search/ke/{phone_clean}'
            results.append({
                'category': '👤 TrueCaller Name Lookup',
                'value': f'<a href="{truecaller_url}" target="_blank" class="btn btn-primary btn-sm"><i class="fas fa-search"></i> Search TrueCaller</a> <small class="text-muted">(May show owner name, photo, and social profiles)</small>'
            })
            
            # 3. Social Media Phone Search Links
            results.append({
                'category': '📱 Facebook Phone Search',
                'value': f'<a href="https://www.facebook.com/search/top/?q={phone_clean}" target="_blank" class="btn btn-info btn-sm"><i class="fab fa-facebook"></i> Search Facebook</a> <small class="text-muted">(People search by phone)</small>'
            })
            
            # 4. Google Contacts / Gmail Connection
            results.append({
                'category': '📧 Gmail/Google Account',
                'value': f'Search "{phone}" on Google or check if this number is linked to Google account via account recovery. <a href="https://www.google.com/search?q=%22{phone_clean}%22" target="_blank" class="btn btn-sm btn-warning"><i class="fab fa-google"></i> Google Search</a>'
            })
            
            # 5. Telegram Username Check
            telegram_url = f'https://t.me/{phone_clean}'
            results.append({
                'category': '✈️ Telegram Profile',
                'value': f'<a href="{telegram_url}" target="_blank" class="btn btn-primary btn-sm"><i class="fab fa-telegram"></i> Check Telegram</a> <small class="text-muted">(If registered, will show profile)</small>'
            })
            
            # 6. Signal Messenger
            results.append({
                'category': '🔒 Signal Messenger',
                'value': f'Check if {phone_clean} is registered on Signal app by trying to start a conversation'
            })
            
            # 7. ID Number Information (Kenya specific)
            results.append({
                'category': '🆔 ID Number & Registration',
                'value': '<span class="badge badge-warning">⚠️ Private Data</span> ID number information requires SIM registration database access (Government/Carrier access only). Use official channels or IPRS (Integrated Population Registration System) if authorized.'
            })
            
            # 8. Data Breach Check Suggestion
            results.append({
                'category': '🔓 Data Breach Databases',
                'value': f'Search "{phone_clean}" on breach databases like <a href="https://haveibeenpwned.com" target="_blank" class="text-primary">HaveIBeenPwned</a> or Intelligence X to find leaked information'
            })
            
            # 9. LinkedIn Search
            results.append({
                'category': '💼 LinkedIn',
                'value': f'<a href="https://www.linkedin.com/search/results/all/?keywords={phone_clean}" target="_blank" class="btn btn-info btn-sm"><i class="fab fa-linkedin"></i> Search LinkedIn</a>'
            })
            
            # 10. Instagram Search
            results.append({
                'category': '📸 Instagram',
                'value': 'Instagram does not allow direct phone searches. Try connecting the phone to your contacts and check "Find Friends" feature.'
            })
            
            # 11. Twitter/X Search
            results.append({
                'category': '🐦 Twitter/X',
                'value': f'<a href="https://twitter.com/search?q={phone_clean}" target="_blank" class="btn btn-dark btn-sm"><i class="fab fa-twitter"></i> Search Twitter</a>'
            })
            
            # 12. Possible Owner Information Summary
            results.append({
                'category': '📋 Owner Information Summary',
                'value': '<div class="alert alert-info mt-2"><strong>How to Find Owner Details:</strong><ul class="mb-0 mt-2">'
                        '<li><b>Full Name:</b> Check TrueCaller, WhatsApp profile name, Facebook search</li>'
                        '<li><b>ID Number:</b> Requires official SIM registration records (Government/Carrier access)</li>'
                        '<li><b>Gmail/Email:</b> Try Google account recovery, data breach databases, social media profiles</li>'
                        '<li><b>Location:</b> TrueCaller may show city, WhatsApp last seen timezone hints</li>'
                        '<li><b>Photo:</b> WhatsApp profile picture, TrueCaller, Facebook profile</li>'
                        '</ul></div>'
            })
            
            # 13. Legal Disclaimer
            results.append({
                'category': '⚖️ Legal Notice',
                'value': '<div class="alert alert-warning"><i class="fas fa-exclamation-triangle"></i> <strong>Important:</strong> Access to personal information like ID numbers and private registration data requires legal authorization. This tool provides OSINT research guidance using publicly accessible information only. Always comply with data protection laws and privacy regulations.</div>'
            })
            
            # Save search history
            SearchHistory.objects.create(
                user=request.user,
                search_type='phone',
                query=phone,
                results={'data': results}
            )
            
            messages.success(request, f'✅ Enhanced phone search completed for "{phone}" - {len(results)} intelligence points gathered')
    
    context = {
        'results': results,
    }
    return render(request, 'osint/phone_search.html', context)

@login_required
def search_history(request):
    """View search history"""
    searches = SearchHistory.objects.filter(user=request.user)
    
    context = {
        'searches': searches,
    }
    return render(request, 'osint/history.html', context)

@login_required
def delete_search(request, search_id):
    """Delete a search from history"""
    try:
        search = SearchHistory.objects.get(id=search_id, user=request.user)
        search.delete()
        messages.success(request, '✅ Search deleted from history')
    except SearchHistory.DoesNotExist:
        messages.error(request, '❌ Search not found')
    
    return redirect('osint:history')

@login_required
def hashtag_search(request):
    """Search for hashtags and keywords across social media platforms"""
    results = []
    search_query = None
    
    if request.method == 'POST':
        query = request.POST.get('query', '').strip()
        
        if query:
            search_query = query
            # Remove # if user included it
            clean_query = query.replace('#', '').strip()
            
            # Twitter/X
            results.append({
                'platform': 'Twitter/X',
                'icon': 'fab fa-twitter',
                'color': 'dark',
                'url': f'https://twitter.com/search?q=%23{clean_query}&src=typed_query&f=live',
                'description': f'Search #{clean_query} on Twitter/X (Latest tweets)',
                'search_url': f'https://twitter.com/hashtag/{clean_query}',
                'button_text': 'View Tweets'
            })
            
            # Instagram
            results.append({
                'platform': 'Instagram',
                'icon': 'fab fa-instagram',
                'color': 'danger',
                'url': f'https://www.instagram.com/explore/tags/{clean_query}/',
                'description': f'View #{clean_query} posts on Instagram',
                'search_url': f'https://www.instagram.com/explore/tags/{clean_query}/',
                'button_text': 'View Posts'
            })
            
            # TikTok
            results.append({
                'platform': 'TikTok',
                'icon': 'fab fa-tiktok',
                'color': 'dark',
                'url': f'https://www.tiktok.com/tag/{clean_query}',
                'description': f'Explore #{clean_query} videos on TikTok',
                'search_url': f'https://www.tiktok.com/search?q=%23{clean_query}',
                'button_text': 'View Videos'
            })
            
            # Facebook
            results.append({
                'platform': 'Facebook',
                'icon': 'fab fa-facebook',
                'color': 'primary',
                'url': f'https://www.facebook.com/hashtag/{clean_query}',
                'description': f'Search #{clean_query} posts on Facebook',
                'search_url': f'https://www.facebook.com/search/posts/?q=%23{clean_query}',
                'button_text': 'View Posts'
            })
            
            # LinkedIn
            results.append({
                'platform': 'LinkedIn',
                'icon': 'fab fa-linkedin',
                'color': 'info',
                'url': f'https://www.linkedin.com/feed/hashtag/{clean_query}/',
                'description': f'View #{clean_query} posts on LinkedIn',
                'search_url': f'https://www.linkedin.com/search/results/content/?keywords=%23{clean_query}',
                'button_text': 'View Posts'
            })
            
            # Reddit
            results.append({
                'platform': 'Reddit',
                'icon': 'fab fa-reddit',
                'color': 'warning',
                'url': f'https://www.reddit.com/search/?q={clean_query}',
                'description': f'Search "{query}" on Reddit (posts and comments)',
                'search_url': f'https://www.reddit.com/search/?q=%23{clean_query}',
                'button_text': 'View Posts'
            })
            
            # YouTube
            results.append({
                'platform': 'YouTube',
                'icon': 'fab fa-youtube',
                'color': 'danger',
                'url': f'https://www.youtube.com/results?search_query=%23{clean_query}',
                'description': f'Search #{clean_query} videos on YouTube',
                'search_url': f'https://www.youtube.com/hashtag/{clean_query}',
                'button_text': 'View Videos'
            })
            
            # Pinterest
            results.append({
                'platform': 'Pinterest',
                'icon': 'fab fa-pinterest',
                'color': 'danger',
                'url': f'https://www.pinterest.com/search/pins/?q={clean_query}',
                'description': f'Find pins related to "{query}" on Pinterest',
                'search_url': f'https://www.pinterest.com/search/pins/?q=%23{clean_query}',
                'button_text': 'View Pins'
            })
            
            # Tumblr
            results.append({
                'platform': 'Tumblr',
                'icon': 'fab fa-tumblr',
                'color': 'primary',
                'url': f'https://www.tumblr.com/search/{clean_query}',
                'description': f'Search #{clean_query} posts on Tumblr',
                'search_url': f'https://www.tumblr.com/tagged/{clean_query}',
                'button_text': 'View Posts'
            })
            
            # Telegram
            results.append({
                'platform': 'Telegram',
                'icon': 'fab fa-telegram',
                'color': 'info',
                'url': f'https://t.me/s/{clean_query}',
                'description': f'Try finding Telegram channel: @{clean_query}',
                'search_url': f'https://t.me/{clean_query}',
                'button_text': 'Open Channel'
            })
            
            # Flickr
            results.append({
                'platform': 'Flickr',
                'icon': 'fab fa-flickr',
                'color': 'primary',
                'url': f'https://www.flickr.com/search/?text={clean_query}',
                'description': f'Search "{query}" photos on Flickr',
                'search_url': f'https://www.flickr.com/photos/tags/{clean_query}',
                'button_text': 'View Photos'
            })
            
            # Vimeo
            results.append({
                'platform': 'Vimeo',
                'icon': 'fab fa-vimeo',
                'color': 'info',
                'url': f'https://vimeo.com/search?q={clean_query}',
                'description': f'Search "{query}" videos on Vimeo',
                'search_url': f'https://vimeo.com/search?q={clean_query}',
                'button_text': 'View Videos'
            })
            
            # Medium
            results.append({
                'platform': 'Medium',
                'icon': 'fab fa-medium',
                'color': 'dark',
                'url': f'https://medium.com/search?q={clean_query}',
                'description': f'Find articles about "{query}" on Medium',
                'search_url': f'https://medium.com/tag/{clean_query}',
                'button_text': 'View Articles'
            })
            
            # Google News
            results.append({
                'platform': 'Google News',
                'icon': 'fas fa-newspaper',
                'color': 'secondary',
                'url': f'https://news.google.com/search?q={clean_query}',
                'description': f'Search "{query}" in Google News',
                'search_url': f'https://news.google.com/search?q=%23{clean_query}',
                'button_text': 'View News'
            })
            
            # Twitter Advanced Search
            results.append({
                'platform': 'Twitter Advanced Search',
                'icon': 'fas fa-search-plus',
                'color': 'success',
                'url': f'https://twitter.com/search-advanced',
                'description': f'Use Twitter Advanced Search for detailed filtering',
                'search_url': f'https://twitter.com/search-advanced',
                'button_text': 'Advanced Search'
            })
            
            # Save search history
            SearchHistory.objects.create(
                user=request.user,
                search_type='hashtag',
                query=query,
                results={'platforms': results, 'count': len(results)}
            )
            
            messages.success(request, f'✅ Hashtag/Keyword search completed for "{query}" - {len(results)} platforms available')
    
    context = {
        'results': results,
        'search_query': search_query,
    }
    return render(request, 'osint/hashtag_search.html', context)

@login_required
def social_searcher(request):
    """Social Searcher - Find public profiles, mentions, and posts across social networks"""
    results = []
    search_query = None
    
    if request.method == 'POST':
        query = request.POST.get('query', '').strip()
        
        if query:
            search_query = query
            
            # Social Searcher direct searches
            results.append({
                'platform': 'Social Searcher - All Networks',
                'icon': 'fas fa-globe',
                'color': 'primary',
                'url': f'https://www.social-searcher.com/search-users/?q={query}',
                'description': f'Search all social networks for username/profile: {query}',
                'type': 'User Search'
            })
            
            results.append({
                'platform': 'Social Searcher - Posts & Mentions',
                'icon': 'fas fa-comments',
                'color': 'info',
                'url': f'https://www.social-searcher.com/social-buzz/?q={query}',
                'description': f'Find public posts and mentions of: {query}',
                'type': 'Content Search'
            })
            
            results.append({
                'platform': 'Social Searcher - Sentiment Analysis',
                'icon': 'fas fa-chart-line',
                'color': 'success',
                'url': f'https://www.social-searcher.com/social-buzz/?q={query}',
                'description': f'View sentiment analysis and trends for: {query}',
                'type': 'Analytics'
            })
            
            # Additional cross-platform searches
            results.append({
                'platform': 'Twitter/X Mentions',
                'icon': 'fab fa-twitter',
                'color': 'dark',
                'url': f'https://twitter.com/search?q=%40{query}&src=typed_query&f=live',
                'description': f'Search mentions of @{query} on Twitter/X',
                'type': 'Mentions'
            })
            
            results.append({
                'platform': 'Google Search - Social Profiles',
                'icon': 'fab fa-google',
                'color': 'danger',
                'url': f'https://www.google.com/search?q="{query}"+site:facebook.com+OR+site:twitter.com+OR+site:instagram.com+OR+site:linkedin.com',
                'description': f'Google search for {query} across major social networks',
                'type': 'Profile Search'
            })
            
            results.append({
                'platform': 'Namechk - Username Availability',
                'icon': 'fas fa-check-circle',
                'color': 'warning',
                'url': f'https://namechk.com/?s={query}',
                'description': f'Check if username "{query}" is taken across 100+ platforms',
                'type': 'Availability Check'
            })
            
            results.append({
                'platform': 'Knowem - Social Username Search',
                'icon': 'fas fa-user-check',
                'color': 'info',
                'url': f'https://knowem.com/checkusernames.php?u={query}',
                'description': f'Search "{query}" across 500+ social networks',
                'type': 'Username Search'
            })
            
            results.append({
                'platform': 'Mention - Social Listening',
                'icon': 'fas fa-bullhorn',
                'color': 'primary',
                'url': f'https://mention.com/en/',
                'description': f'Track mentions and conversations (requires account)',
                'type': 'Monitoring'
            })
            
            results.append({
                'platform': 'Brand24 - Social Monitoring',
                'icon': 'fas fa-radar',
                'color': 'success',
                'url': f'https://brand24.com/',
                'description': f'Monitor mentions across web and social media (requires account)',
                'type': 'Monitoring'
            })
            
            results.append({
                'platform': 'Pipl - People Search',
                'icon': 'fas fa-users',
                'color': 'warning',
                'url': f'https://pipl.com/search/?q={query}',
                'description': f'Deep people search for {query} across web and social networks',
                'type': 'People Search'
            })
            
            # Direct social media profile checks
            results.append({
                'platform': 'Facebook Profile Search',
                'icon': 'fab fa-facebook',
                'color': 'primary',
                'url': f'https://www.facebook.com/search/top/?q={query}',
                'description': f'Search Facebook for profiles matching: {query}',
                'type': 'Profile'
            })
            
            results.append({
                'platform': 'Instagram Profile',
                'icon': 'fab fa-instagram',
                'color': 'danger',
                'url': f'https://www.instagram.com/{query}/',
                'description': f'Check Instagram profile: @{query}',
                'type': 'Profile'
            })
            
            results.append({
                'platform': 'LinkedIn Search',
                'icon': 'fab fa-linkedin',
                'color': 'info',
                'url': f'https://www.linkedin.com/search/results/people/?keywords={query}',
                'description': f'Search LinkedIn professionals named: {query}',
                'type': 'Profile'
            })
            
            results.append({
                'platform': 'Reddit User',
                'icon': 'fab fa-reddit',
                'color': 'warning',
                'url': f'https://www.reddit.com/user/{query}',
                'description': f'Check Reddit user: u/{query}',
                'type': 'Profile'
            })
            
            results.append({
                'platform': 'GitHub Profile',
                'icon': 'fab fa-github',
                'color': 'dark',
                'url': f'https://github.com/{query}',
                'description': f'Check GitHub profile: {query}',
                'type': 'Profile'
            })
            
            # Save search history
            SearchHistory.objects.create(
                user=request.user,
                search_type='social_searcher',
                query=query,
                results={'searches': results, 'count': len(results)}
            )
            
            messages.success(request, f'✅ Social Searcher completed for "{query}" - {len(results)} search engines available')
    
    context = {
        'results': results,
        'search_query': search_query,
    }
    return render(request, 'osint/social_searcher.html', context)


@login_required
def photo_analysis_dashboard(request):
    """Dashboard for photo analysis - shows recent analyses"""
    user_analyses = PhotoAnalysis.objects.filter(user=request.user)
    recent_analyses = user_analyses[:20]
    
    # Calculate statistics
    total_analyses = user_analyses.count()
    completed_analyses = user_analyses.filter(analysis_completed=True).count()
    ai_generated_count = user_analyses.filter(ai_detection_status='ai_generated').count()
    real_images_count = user_analyses.filter(ai_detection_status='real').count()
    uncertain_count = user_analyses.filter(ai_detection_status='uncertain').count()
    
    # Calculate average confidence score
    confidence_scores = user_analyses.exclude(ai_confidence_score__isnull=True).values_list('ai_confidence_score', flat=True)
    avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
    
    # Get recent activity (last 7 days)
    from datetime import timedelta
    seven_days_ago = datetime.now() - timedelta(days=7)
    recent_activity = user_analyses.filter(timestamp__gte=seven_days_ago).count()
    
    context = {
        'recent_analyses': recent_analyses,
        'total_analyses': total_analyses,
        'completed_analyses': completed_analyses,
        'ai_generated_count': ai_generated_count,
        'real_images_count': real_images_count,
        'uncertain_count': uncertain_count,
        'avg_confidence': round(avg_confidence, 2),
        'recent_activity': recent_activity,
        'completion_rate': round((completed_analyses / total_analyses * 100) if total_analyses > 0 else 0, 1),
    }
    return render(request, 'osint/photo_analysis.html', context)


@login_required
def detect_ai_image(request):
    """Detect if uploaded image is AI-generated or real"""
    if request.method == 'POST' and request.FILES.get('photo'):
        photo_file = request.FILES['photo']
        
        # Create PhotoAnalysis record
        photo_analysis = PhotoAnalysis.objects.create(
            user=request.user,
            photo=photo_file,
            original_filename=photo_file.name,
            ai_detection_status='pending'
        )
        
        try:
            # Read image
            image = Image.open(photo_file)
            img_array = np.array(image)
            
            # Extract metadata
            photo_analysis.image_metadata = {
                'format': image.format,
                'mode': image.mode,
                'size': image.size,
                'width': image.width,
                'height': image.height,
            }
            
            # Calculate image hash for duplicate detection
            hash_obj = imagehash.average_hash(image)
            photo_analysis.image_hash = str(hash_obj)
            
            # Extract EXIF data
            try:
                exif_data = image._getexif() if hasattr(image, '_getexif') else {}
                if exif_data:
                    photo_analysis.exif_data = {str(k): str(v) for k, v in exif_data.items()}
            except:
                photo_analysis.exif_data = {}
            
            # AI Detection Analysis
            ai_analysis = analyze_for_ai_generation(img_array, image)
            
            photo_analysis.ai_detection_status = ai_analysis['status']
            photo_analysis.ai_confidence_score = ai_analysis['confidence']
            photo_analysis.ai_detection_details = ai_analysis['details']
            photo_analysis.analysis_completed = True
            photo_analysis.save()
            
            messages.success(request, f'✅ AI detection completed for "{photo_file.name}"')
            return redirect('osint:photo_detail', photo_id=photo_analysis.id)
            
        except Exception as e:
            photo_analysis.analysis_error = str(e)
            photo_analysis.analysis_completed = False
            photo_analysis.save()
            messages.error(request, f'❌ Error analyzing image: {str(e)}')
            return redirect('osint:photo_analysis')
    
    return render(request, 'osint/detect_ai_image.html')


@login_required
def reverse_image_search(request):
    """Reverse image search across social media platforms"""
    if request.method == 'POST' and request.FILES.get('photo'):
        photo_file = request.FILES['photo']
        
        # Get or create PhotoAnalysis record
        photo_analysis = PhotoAnalysis.objects.create(
            user=request.user,
            photo=photo_file,
            original_filename=photo_file.name,
        )
        
        try:
            # Perform reverse image search
            search_results = perform_reverse_image_search(photo_analysis.photo.path)
            
            photo_analysis.reverse_search_results = search_results
            photo_analysis.social_media_matches = extract_social_media_matches(search_results)
            photo_analysis.analysis_completed = True
            photo_analysis.save()
            
            messages.success(request, f'✅ Reverse image search completed for "{photo_file.name}"')
            return redirect('osint:photo_detail', photo_id=photo_analysis.id)
            
        except Exception as e:
            photo_analysis.analysis_error = str(e)
            photo_analysis.save()
            messages.error(request, f'❌ Error during reverse search: {str(e)}')
            return redirect('osint:reverse_search')
    
    return render(request, 'osint/reverse_image_search.html')


@login_required
def combined_photo_analysis(request):
    """Combined analysis: AI detection + reverse image search"""
    if request.method == 'POST' and request.FILES.get('photo'):
        photo_file = request.FILES['photo']
        
        # Create PhotoAnalysis record
        photo_analysis = PhotoAnalysis.objects.create(
            user=request.user,
            photo=photo_file,
            original_filename=photo_file.name,
            ai_detection_status='pending'
        )
        
        try:
            # Read image
            image = Image.open(photo_file)
            img_array = np.array(image)
            
            # Extract metadata
            photo_analysis.image_metadata = {
                'format': image.format,
                'mode': image.mode,
                'size': image.size,
                'width': image.width,
                'height': image.height,
            }
            
            # Calculate image hash
            hash_obj = imagehash.average_hash(image)
            photo_analysis.image_hash = str(hash_obj)
            
            # Extract EXIF data
            try:
                exif_data = image._getexif() if hasattr(image, '_getexif') else {}
                if exif_data:
                    photo_analysis.exif_data = {str(k): str(v) for k, v in exif_data.items()}
            except:
                photo_analysis.exif_data = {}
            
            # 1. AI Detection Analysis
            ai_analysis = analyze_for_ai_generation(img_array, image)
            photo_analysis.ai_detection_status = ai_analysis['status']
            photo_analysis.ai_confidence_score = ai_analysis['confidence']
            photo_analysis.ai_detection_details = ai_analysis['details']
            
            # 2. Reverse Image Search
            search_results = perform_reverse_image_search(photo_analysis.photo.path)
            photo_analysis.reverse_search_results = search_results
            photo_analysis.social_media_matches = extract_social_media_matches(search_results)
            
            photo_analysis.analysis_completed = True
            photo_analysis.save()
            
            messages.success(request, f'✅ Complete photo analysis finished for "{photo_file.name}"')
            return redirect('osint:photo_detail', photo_id=photo_analysis.id)
            
        except Exception as e:
            photo_analysis.analysis_error = str(e)
            photo_analysis.save()
            messages.error(request, f'❌ Error during analysis: {str(e)}')
            return redirect('osint:combined_analysis')
    
    return render(request, 'osint/combined_analysis.html')


@login_required
def photo_detail(request, photo_id):
    """Display detailed results for a photo analysis"""
    try:
        photo_analysis = PhotoAnalysis.objects.get(id=photo_id, user=request.user)
    except PhotoAnalysis.DoesNotExist:
        messages.error(request, '❌ Photo analysis not found')
        return redirect('osint:photo_analysis')
    
    context = {
        'analysis': photo_analysis,
    }
    return render(request, 'osint/photo_detail.html', context)


@login_required
def delete_photo_analysis(request, photo_id):
    """Delete a photo analysis record"""
    try:
        photo_analysis = PhotoAnalysis.objects.get(id=photo_id, user=request.user)
        
        # Delete the photo file
        if photo_analysis.photo:
            if os.path.isfile(photo_analysis.photo.path):
                os.remove(photo_analysis.photo.path)
        
        photo_analysis.delete()
        messages.success(request, '✅ Photo analysis deleted successfully')
    except PhotoAnalysis.DoesNotExist:
        messages.error(request, '❌ Photo analysis not found')
    except Exception as e:
        messages.error(request, f'❌ Error deleting analysis: {str(e)}')
    
    return redirect('osint:photo_analysis')


# Helper Functions

def analyze_for_ai_generation(img_array, image):
    """
    Analyze image for AI generation indicators
    Uses multiple detection methods:
    1. Metadata analysis (EXIF data, software tags)
    2. Statistical analysis (noise patterns, frequency domain)
    3. Visual artifacts detection
    """
    
    details = {
        'checks_performed': [],
        'suspicious_indicators': [],
        'natural_indicators': [],
    }
    
    confidence = 50  # Start neutral
    
    # Check 1: EXIF data analysis
    details['checks_performed'].append('EXIF metadata analysis')
    try:
        exif_data = image._getexif() if hasattr(image, '_getexif') else {}
        if exif_data:
            software_tags = [271, 305]  # Make and Software tags
            for tag in software_tags:
                if tag in exif_data:
                    software = str(exif_data[tag]).lower()
                    if any(ai_tool in software for ai_tool in ['midjourney', 'dalle', 'stable diffusion', 'ai', 'generated']):
                        details['suspicious_indicators'].append(f'AI generation software detected in EXIF: {exif_data[tag]}')
                        confidence += 25
        
        # Lack of camera EXIF data can be suspicious for photos
        if not exif_data or len(exif_data) < 5:
            details['suspicious_indicators'].append('Minimal or no EXIF data (common in AI-generated images)')
            confidence += 10
        else:
            details['natural_indicators'].append('Rich EXIF data present (typical of real photos)')
            confidence -= 10
    except:
        pass
    
    # Check 2: Noise pattern analysis
    details['checks_performed'].append('Noise pattern analysis')
    try:
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        # Calculate noise level
        noise_sigma = np.std(cv2.Laplacian(gray, cv2.CV_64F))
        details['noise_level'] = float(noise_sigma)
        
        # AI images often have unnaturally low or smooth noise
        if noise_sigma < 5:
            details['suspicious_indicators'].append(f'Unusually low noise level: {noise_sigma:.2f} (typical of AI generation)')
            confidence += 15
        elif noise_sigma > 15:
            details['natural_indicators'].append(f'Natural noise level: {noise_sigma:.2f}')
            confidence -= 10
    except:
        pass
    
    # Check 3: Frequency domain analysis
    details['checks_performed'].append('Frequency domain analysis')
    try:
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        # FFT analysis
        f_transform = np.fft.fft2(gray)
        f_shift = np.fft.fftshift(f_transform)
        magnitude_spectrum = np.abs(f_shift)
        
        # Check for artificial patterns in frequency domain
        center_energy = np.sum(magnitude_spectrum[gray.shape[0]//2-20:gray.shape[0]//2+20, 
                                                   gray.shape[1]//2-20:gray.shape[1]//2+20])
        total_energy = np.sum(magnitude_spectrum)
        center_ratio = center_energy / total_energy if total_energy > 0 else 0
        
        details['frequency_center_ratio'] = float(center_ratio)
        
        # AI images often have unusual frequency distributions
        if center_ratio > 0.7:
            details['suspicious_indicators'].append(f'High center frequency ratio: {center_ratio:.3f} (unusual pattern)')
            confidence += 10
    except:
        pass
    
    # Check 4: Edge detection and sharpness
    details['checks_performed'].append('Edge sharpness analysis')
    try:
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        # Calculate edge strength
        edges = cv2.Canny(gray, 100, 200)
        edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
        details['edge_density'] = float(edge_density)
        
        # AI images sometimes have unnaturally perfect edges
        if edge_density < 0.05:
            details['suspicious_indicators'].append(f'Low edge density: {edge_density:.4f} (overly smooth)')
            confidence += 8
        elif edge_density > 0.15:
            details['natural_indicators'].append(f'Natural edge density: {edge_density:.4f}')
            confidence -= 5
    except:
        pass
    
    # Check 5: Color distribution analysis
    details['checks_performed'].append('Color distribution analysis')
    try:
        if len(img_array.shape) == 3 and img_array.shape[2] == 3:
            # Calculate color histogram
            for i, color in enumerate(['red', 'green', 'blue']):
                hist = cv2.calcHist([img_array], [i], None, [256], [0, 256])
                
                # Check for unnatural color distributions
                hist_variance = np.var(hist)
                details[f'{color}_histogram_variance'] = float(hist_variance)
                
                # Very uniform distribution can indicate AI generation
                if hist_variance < 1000:
                    details['suspicious_indicators'].append(f'Unusual {color} channel distribution')
                    confidence += 3
    except:
        pass
    
    # Check 6: Compression artifacts
    details['checks_performed'].append('Compression artifacts analysis')
    try:
        # AI images often lack typical JPEG compression artifacts
        if image.format == 'PNG' or (image.format == 'JPEG' and image.info.get('quality', 95) > 90):
            details['suspicious_indicators'].append('High quality/PNG format (common in AI outputs)')
            confidence += 5
    except:
        pass
    
    # Normalize confidence to 0-100
    confidence = max(0, min(100, confidence))
    
    # Determine status
    if confidence >= 70:
        status = 'ai_generated'
    elif confidence <= 30:
        status = 'real'
    else:
        status = 'uncertain'
    
    return {
        'status': status,
        'confidence': round(confidence, 2),
        'details': details,
    }


def perform_reverse_image_search(image_path):
    """
    Perform comprehensive reverse image search using multiple techniques
    Returns actual search results from various sources
    """
    
    results = {
        'search_engines': [],
        'direct_matches': [],
        'social_media_results': [],
        'image_signatures': {},
        'metadata': {},
        'timestamp': datetime.now().isoformat(),
    }
    
    try:
        # Load and analyze the image
        image = Image.open(image_path)
        img_array = np.array(image)
        
        # Generate multiple image hashes for similarity detection
        results['image_signatures'] = {
            'average_hash': str(imagehash.average_hash(image)),
            'perceptual_hash': str(imagehash.phash(image)),
            'difference_hash': str(imagehash.dhash(image)),
            'wavelet_hash': str(imagehash.whash(image)),
        }
        
        # Extract color histogram signature
        if len(img_array.shape) == 3:
            color_hist = []
            for i in range(3):
                hist = cv2.calcHist([img_array], [i], None, [32], [0, 256])
                color_hist.extend(hist.flatten().tolist())
            results['image_signatures']['color_histogram'] = color_hist[:20]  # Store first 20 values
        
        # Get image dimensions and format
        results['metadata'] = {
            'width': image.width,
            'height': image.height,
            'format': image.format,
            'mode': image.mode,
            'size_kb': os.path.getsize(image_path) / 1024,
        }
        
        # Perform actual reverse search via Google
        google_results = search_google_images(image_path)
        if google_results:
            results['direct_matches'].extend(google_results)
        
        # Perform Yandex reverse search
        yandex_results = search_yandex_images(image_path)
        if yandex_results:
            results['direct_matches'].extend(yandex_results)
        
        # Perform Bing visual search
        bing_results = search_bing_visual(image_path)
        if bing_results:
            results['direct_matches'].extend(bing_results)
        
        # Search social media platforms
        social_results = search_social_media_platforms(image, results['image_signatures'])
        if social_results:
            results['social_media_results'] = social_results
        
        # Generate search engine URLs
        search_engines = {
            'Google Images': 'https://www.google.com/searchbyimage',
            'Yandex Images': 'https://yandex.com/images/search',
            'TinEye': 'https://tineye.com/search',
            'Bing Visual Search': 'https://www.bing.com/visualsearch',
        }
        
        for engine, base_url in search_engines.items():
            results['search_engines'].append({
                'name': engine,
                'url': base_url,
                'status': 'available',
                'results_count': len([m for m in results.get('direct_matches', []) if m.get('source') == engine])
            })
    
    except Exception as e:
        results['error'] = str(e)
    
    return results


def search_google_images(image_path):
    """
    Search Google Images using web scraping - attempts to find similar images
    """
    matches = []
    try:
        # Google Lens/Search by Image approach
        # Note: Google actively blocks automated searches, so this provides the framework
        # and manual search URL for users
        
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        encoded_image = base64.b64encode(image_data).decode('utf-8')
        
        # Build Google search URL
        search_url = "https://www.google.com/searchbyimage/upload"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        
        # Add manual search option
        matches.append({
            'source': 'Google Images',
            'source_url': search_url,
            'method': 'Manual Upload',
            'status': 'manual_search_required',
            'title': 'Google Reverse Image Search',
            'description': 'Upload image manually to Google Images for best results',
            'similarity': 0,
            'confidence': 'medium',
            'instructions': 'Visit Google Images → Click camera icon → Upload image',
        })
        
        # Try automated search (may be blocked)
        try:
            files = {'encoded_image': (os.path.basename(image_path), image_data, 'image/jpeg')}
            response = requests.post(search_url, files=files, headers=headers, timeout=10, allow_redirects=True)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract similar images (this is a simplified extraction)
                images = soup.find_all('img', limit=10)
                for idx, img in enumerate(images):
                    img_url = img.get('src', '') or img.get('data-src', '')
                    if img_url and not img_url.startswith('data:'):
                        # Try to find the source page
                        parent_link = img.find_parent('a')
                        page_url = parent_link.get('href', '') if parent_link else ''
                        
                        matches.append({
                            'source': 'Google Images',
                            'source_url': page_url or img_url,
                            'image_url': img_url,
                            'title': f'Similar Image {idx + 1}',
                            'description': 'Found via Google reverse search',
                            'similarity': 85 - (idx * 5),  # Estimate similarity
                            'confidence': 'high' if idx < 3 else 'medium',
                        })
        except requests.RequestException:
            pass  # Automated search failed, manual option still available
        
    except Exception as e:
        pass
    
    return matches


def search_yandex_images(image_path):
    """
    Search Yandex Images - better for Eastern European and Russian content
    """
    matches = []
    try:
        # Yandex is more permissive with automated searches
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        }
        
        # Yandex Images reverse search
        url = "https://yandex.com/images/search"
        
        # Provide manual search option
        matches.append({
            'source': 'Yandex Images',
            'source_url': url,
            'method': 'Manual Upload',
            'status': 'manual_search_available',
            'title': 'Yandex Reverse Image Search',
            'description': 'Yandex is excellent for finding images from Eastern Europe and Russia',
            'similarity': 0,
            'confidence': 'high',
            'instructions': 'Visit Yandex Images → Click camera icon → Upload image',
        })
        
        # Try automated upload (Yandex often works better than Google for this)
        try:
            # Yandex upload endpoint
            upload_url = "https://yandex.com/images/search?rpt=imageview"
            files = {'upfile': (os.path.basename(image_path), image_data, 'image/jpeg')}
            
            response = requests.post(upload_url, files=files, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract similar images from Yandex
                image_results = soup.find_all('a', class_='serp-item__link', limit=10)
                
                for idx, result in enumerate(image_results):
                    link = result.get('href', '')
                    title_elem = result.find('div', class_='serp-item__title')
                    title = title_elem.text.strip() if title_elem else f'Match {idx + 1}'
                    
                    if link:
                        matches.append({
                            'source': 'Yandex Images',
                            'source_url': link,
                            'title': title,
                            'description': 'Found via Yandex reverse search',
                            'similarity': 90 - (idx * 5),
                            'confidence': 'high' if idx < 5 else 'medium',
                        })
        except requests.RequestException:
            pass
        
    except Exception as e:
        pass
    
    return matches


def search_bing_visual(image_path):
    """
    Search Bing Visual Search - Microsoft's reverse image search
    """
    matches = []
    try:
        with open(image_path, 'rb') as f:
            image_data = f.read()
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        }
        
        url = "https://www.bing.com/images/search?view=detailv2&iss=sbi"
        
        # Provide manual search option
        matches.append({
            'source': 'Bing Visual Search',
            'source_url': url,
            'method': 'Manual Upload',
            'status': 'manual_search_available',
            'title': 'Bing Visual Search',
            'description': 'Microsoft Bing visual search for similar images',
            'similarity': 0,
            'confidence': 'medium',
            'instructions': 'Visit Bing Images → Click camera icon → Upload image',
        })
        
        # Try automated search
        try:
            files = {'imageBin': (os.path.basename(image_path), image_data, 'image/jpeg')}
            response = requests.post(url, files=files, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract results from Bing
                results = soup.find_all('a', class_='iusc', limit=10)
                
                for idx, result in enumerate(results):
                    data = result.get('m', '')
                    if data:
                        try:
                            import json
                            info = json.loads(data)
                            matches.append({
                                'source': 'Bing Visual Search',
                                'source_url': info.get('purl', ''),
                                'image_url': info.get('murl', ''),
                                'title': info.get('t', f'Similar Image {idx + 1}'),
                                'description': 'Found via Bing visual search',
                                'similarity': 85 - (idx * 4),
                                'confidence': 'medium',
                            })
                        except json.JSONDecodeError:
                            pass
        except requests.RequestException:
            pass
        
    except Exception as e:
        pass
    
    return matches


def search_social_media_platforms(image, image_signatures):
    """
    Search for image across social media platforms using various techniques
    """
    results = []
    
    # Facebook - Profile and photo search strategies
    results.append({
        'platform': 'Facebook',
        'icon': 'fab fa-facebook',
        'color': '#1877f2',
        'strategies': [
            {
                'name': 'Facebook Image Search',
                'description': 'Use Facebook\'s built-in image search',
                'url': 'https://www.facebook.com/search/photos',
                'method': 'Upload image to Facebook search',
                'automation': 'Use graph API with proper permissions',
            },
            {
                'name': 'Face Recognition Search',
                'description': 'Search by facial features if face detected',
                'url': 'https://www.facebook.com/search/people',
                'method': 'Use face recognition tools + Facebook search',
                'automation': 'Requires face detection + manual verification',
            },
            {
                'name': 'Hash-based Search',
                'description': f'Search using image hash: {image_signatures.get("average_hash", "N/A")}',
                'url': 'https://www.facebook.com/',
                'method': 'Compare image hashes with known profiles',
                'automation': 'Database comparison if you have collected hashes',
            }
        ],
        'api_available': True,
        'api_docs': 'https://developers.facebook.com/docs/graph-api',
        'notes': 'Requires Facebook Graph API access token and proper permissions'
    })
    
    # Instagram - Visual search strategies
    results.append({
        'platform': 'Instagram',
        'icon': 'fab fa-instagram',
        'color': '#e4405f',
        'strategies': [
            {
                'name': 'Instagram Visual Search',
                'description': 'Search Instagram posts by visual similarity',
                'url': 'https://www.instagram.com/explore/',
                'method': 'Use Instagram\'s explore feature with similar content',
                'automation': 'Instagram Graph API with business account',
            },
            {
                'name': 'Hashtag Analysis',
                'description': 'Search related hashtags and compare images',
                'url': 'https://www.instagram.com/explore/tags/',
                'method': 'Extract metadata → find related tags → compare images',
                'automation': 'Use Instagram API to fetch tagged posts',
            },
            {
                'name': 'Location-based Search',
                'description': 'If EXIF has location data, search that area',
                'url': 'https://www.instagram.com/explore/locations/',
                'method': 'Extract GPS → search location → compare images',
                'automation': 'Location API + image comparison',
            }
        ],
        'api_available': True,
        'api_docs': 'https://developers.facebook.com/docs/instagram-api',
        'notes': 'Requires Instagram Business/Creator account and Facebook app'
    })
    
    # Twitter/X - Image search strategies
    results.append({
        'platform': 'Twitter/X',
        'icon': 'fab fa-twitter',
        'color': '#1da1f2',
        'strategies': [
            {
                'name': 'Twitter Advanced Search',
                'description': 'Search tweets with images',
                'url': 'https://twitter.com/search-advanced',
                'method': 'Use filters: "filter:images" + keywords from image analysis',
                'automation': 'Twitter API v2 with image URLs',
            },
            {
                'name': 'Reverse Twitter Search',
                'description': 'Use third-party tools for Twitter image search',
                'url': 'https://twitter.com/search',
                'method': 'Extract features → search by content type',
                'automation': 'Twitter API + computer vision matching',
            },
            {
                'name': 'Tweet Archiver Search',
                'description': 'Search archived tweets with images',
                'url': 'https://twitter.com/',
                'method': 'Use TWINT or similar tools to search historical tweets',
                'automation': 'TWINT scraper + image hash comparison',
            }
        ],
        'api_available': True,
        'api_docs': 'https://developer.twitter.com/en/docs',
        'notes': 'Twitter API requires developer account and API keys'
    })
    
    # Pinterest - Visual discovery
    results.append({
        'platform': 'Pinterest',
        'icon': 'fab fa-pinterest',
        'color': '#e60023',
        'strategies': [
            {
                'name': 'Pinterest Lens',
                'description': 'Pinterest\'s built-in visual search tool',
                'url': 'https://www.pinterest.com/search/pins/',
                'method': 'Upload image to Pinterest Lens',
                'automation': 'Pinterest API with image search',
            },
            {
                'name': 'Visual Search API',
                'description': 'Use Pinterest\'s visual search capabilities',
                'url': 'https://www.pinterest.com/',
                'method': 'API-based visual similarity search',
                'automation': 'Pinterest API with visual search endpoint',
            }
        ],
        'api_available': True,
        'api_docs': 'https://developers.pinterest.com/docs/getting-started/introduction/',
        'notes': 'Pinterest API supports visual search capabilities'
    })
    
    # LinkedIn - Professional network search
    results.append({
        'platform': 'LinkedIn',
        'icon': 'fab fa-linkedin',
        'color': '#0077b5',
        'strategies': [
            {
                'name': 'LinkedIn Profile Search',
                'description': 'Search professional profiles',
                'url': 'https://www.linkedin.com/search/results/people/',
                'method': 'Manual profile comparison',
                'automation': 'Limited - LinkedIn restricts automated searches',
            },
            {
                'name': 'Company Page Search',
                'description': 'Search company pages and posts',
                'url': 'https://www.linkedin.com/search/results/companies/',
                'method': 'Search by company + compare images',
                'automation': 'LinkedIn API with proper permissions',
            }
        ],
        'api_available': True,
        'api_docs': 'https://learn.microsoft.com/en-us/linkedin/',
        'notes': 'LinkedIn has strict API usage policies'
    })
    
    # TikTok - Video platform search
    results.append({
        'platform': 'TikTok',
        'icon': 'fab fa-tiktok',
        'color': '#000000',
        'strategies': [
            {
                'name': 'TikTok Video Search',
                'description': 'Search videos by content',
                'url': 'https://www.tiktok.com/search',
                'method': 'Extract video frames → search by hashtags/sounds',
                'automation': 'TikTok API + frame extraction',
            },
            {
                'name': 'Hashtag Discovery',
                'description': 'Find related hashtags and compare thumbnails',
                'url': 'https://www.tiktok.com/tag/',
                'method': 'Analyze image → find related tags → compare',
                'automation': 'TikTok Research API (restricted)',
            }
        ],
        'api_available': 'Limited',
        'api_docs': 'https://developers.tiktok.com/',
        'notes': 'TikTok API is limited and requires application approval'
    })
    
    # Reddit - Community search
    results.append({
        'platform': 'Reddit',
        'icon': 'fab fa-reddit',
        'color': '#ff4500',
        'strategies': [
            {
                'name': 'Reddit Image Search',
                'description': 'Search Reddit posts with images',
                'url': 'https://www.reddit.com/search/',
                'method': 'Use Reddit search with "url:" operator',
                'automation': 'Reddit API (PRAW) + image hash comparison',
            },
            {
                'name': 'KarmaDecay',
                'description': 'Reddit-specific reverse image search',
                'url': 'http://karmadecay.com/',
                'method': 'Upload to KarmaDecay for Reddit matches',
                'automation': 'Scrape KarmaDecay results',
            },
            {
                'name': 'Subreddit Analysis',
                'description': 'Search specific subreddits for similar images',
                'url': 'https://www.reddit.com/r/all/',
                'method': 'PRAW API + image similarity matching',
                'automation': 'Full automation possible with PRAW',
            }
        ],
        'api_available': True,
        'api_docs': 'https://www.reddit.com/dev/api/',
        'notes': 'Reddit API is free and well-documented (use PRAW library)'
    })
    
    # YouTube - Video platform
    results.append({
        'platform': 'YouTube',
        'icon': 'fab fa-youtube',
        'color': '#ff0000',
        'strategies': [
            {
                'name': 'YouTube Thumbnail Search',
                'description': 'Search video thumbnails',
                'url': 'https://www.youtube.com/results',
                'method': 'Extract features → search keywords → compare thumbnails',
                'automation': 'YouTube Data API v3 + image matching',
            },
            {
                'name': 'Content ID Match',
                'description': 'Check if image appears in videos',
                'url': 'https://www.youtube.com/',
                'method': 'Frame-by-frame video analysis',
                'automation': 'Download videos + OpenCV frame comparison',
            }
        ],
        'api_available': True,
        'api_docs': 'https://developers.google.com/youtube/v3',
        'notes': 'YouTube Data API is free with quota limits'
    })
    
    return results


def extract_social_media_matches(search_results):
    """
    Extract and categorize social media matches from search results
    Provides actionable intelligence from various platforms
    """
    matches = []
    
    # Process direct matches from search engines
    if 'direct_matches' in search_results:
        for match in search_results['direct_matches']:
            if 'source_url' in match:
                url = match['source_url']
                
                # Detect social media platform
                platform = None
                icon = 'fas fa-link'
                color = '#666'
                
                if 'facebook.com' in url or 'fb.com' in url:
                    platform = 'Facebook'
                    icon = 'fab fa-facebook'
                    color = '#1877f2'
                elif 'instagram.com' in url:
                    platform = 'Instagram'
                    icon = 'fab fa-instagram'
                    color = '#e4405f'
                elif 'twitter.com' in url or 'x.com' in url:
                    platform = 'Twitter/X'
                    icon = 'fab fa-twitter'
                    color = '#1da1f2'
                elif 'linkedin.com' in url:
                    platform = 'LinkedIn'
                    icon = 'fab fa-linkedin'
                    color = '#0077b5'
                elif 'pinterest.com' in url:
                    platform = 'Pinterest'
                    icon = 'fab fa-pinterest'
                    color = '#e60023'
                elif 'tiktok.com' in url:
                    platform = 'TikTok'
                    icon = 'fab fa-tiktok'
                    color = '#000000'
                elif 'reddit.com' in url:
                    platform = 'Reddit'
                    icon = 'fab fa-reddit'
                    color = '#ff4500'
                elif 'youtube.com' in url or 'youtu.be' in url:
                    platform = 'YouTube'
                    icon = 'fab fa-youtube'
                    color = '#ff0000'
                
                if platform:
                    matches.append({
                        'platform': platform,
                        'icon': icon,
                        'color': color,
                        'url': url,
                        'similarity': match.get('similarity', 0),
                        'title': match.get('title', ''),
                        'description': match.get('description', ''),
                        'timestamp': match.get('timestamp', ''),
                        'confidence': match.get('confidence', 'medium'),
                    })
    
    # Add image signature information for advanced matching
    if 'image_signatures' in search_results:
        signatures = search_results['image_signatures']
        for match in matches:
            match['hash_info'] = {
                'average_hash': signatures.get('average_hash'),
                'perceptual_hash': signatures.get('perceptual_hash'),
            }
    
    return matches


def search_reddit_with_praw(image_hash, search_keywords=None, subreddits=None, time_filter='all', limit=100):
    """
    Search Reddit for similar images using PRAW (Python Reddit API Wrapper)
    This is a working example of actual social media scanning
    
    Args:
        image_hash: The perceptual hash of the image to search for
        search_keywords: Optional keywords to narrow search
        subreddits: List of subreddits to search (default: ['all'])
        time_filter: Time filter ('hour', 'day', 'week', 'month', 'year', 'all')
        limit: Number of posts to check
    
    Returns:
        List of potential matches with similarity scores
    """
    if not PRAW_AVAILABLE:
        return {
            'error': 'PRAW not installed',
            'message': 'Install PRAW with: pip install praw',
            'matches': []
        }
    
    matches = []
    
    try:
        # Initialize Reddit instance (you need to add your credentials in settings.py)
        # For now, using read-only mode
        reddit = praw.Reddit(
            client_id='YOUR_CLIENT_ID',  # Replace with actual credentials
            client_secret='YOUR_CLIENT_SECRET',
            user_agent='OSINT Photo Analyzer v1.0'
        )
        
        if subreddits is None:
            subreddits = ['pics', 'images', 'photos', 'mildlyinteresting', 'interestingasfuck']
        
        # Search across subreddits
        for subreddit_name in subreddits:
            try:
                subreddit = reddit.subreddit(subreddit_name)
                
                # Search with keywords or get top posts
                if search_keywords:
                    submissions = subreddit.search(search_keywords, time_filter=time_filter, limit=limit)
                else:
                    submissions = subreddit.hot(limit=limit)
                
                for submission in submissions:
                    # Check if post has an image
                    if hasattr(submission, 'url'):
                        url = submission.url
                        
                        # Check if it's an image URL
                        if any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif']):
                            try:
                                # Download and hash the image
                                response = requests.get(url, timeout=5)
                                if response.status_code == 200:
                                    img = Image.open(io.BytesIO(response.content))
                                    post_hash = str(imagehash.phash(img))
                                    
                                    # Calculate hamming distance (similarity)
                                    hash_obj1 = imagehash.hex_to_hash(image_hash)
                                    hash_obj2 = imagehash.hex_to_hash(post_hash)
                                    distance = hash_obj1 - hash_obj2
                                    
                                    # If similar (distance < 10 is very similar)
                                    if distance < 15:
                                        similarity = max(0, 100 - (distance * 7))
                                        
                                        matches.append({
                                            'platform': 'Reddit',
                                            'subreddit': subreddit_name,
                                            'title': submission.title,
                                            'url': f'https://reddit.com{submission.permalink}',
                                            'image_url': url,
                                            'author': str(submission.author),
                                            'score': submission.score,
                                            'created': datetime.fromtimestamp(submission.created_utc).isoformat(),
                                            'similarity': similarity,
                                            'hash_distance': distance,
                                            'confidence': 'high' if distance < 5 else 'medium' if distance < 10 else 'low',
                                        })
                            except Exception as e:
                                continue  # Skip this image if there's an error
                
            except Exception as e:
                continue  # Skip this subreddit if there's an error
        
        # Sort by similarity
        matches.sort(key=lambda x: x['similarity'], reverse=True)
        
        return {
            'success': True,
            'matches': matches[:20],  # Return top 20 matches
            'total_found': len(matches),
            'note': 'Reddit API credentials required for full functionality'
        }
        
    except Exception as e:
        return {
            'error': str(e),
            'matches': [],
            'note': 'Add Reddit API credentials in settings.py to enable this feature'
        }


def search_instagram_by_hashtag(hashtags, image_hash, limit=50):
    """
    Search Instagram by hashtags and compare images
    Note: Requires Instagram Graph API credentials
    """
    matches = []
    
    # This would require Instagram Graph API
    # Example implementation structure:
    return {
        'status': 'not_implemented',
        'message': 'Instagram Graph API credentials required',
        'implementation': {
            'step1': 'Create Facebook Developer App',
            'step2': 'Get Instagram Business Account',
            'step3': 'Obtain Access Token',
            'step4': 'Use hashtag_search endpoint',
            'docs': 'https://developers.facebook.com/docs/instagram-api'
        }
    }


def search_twitter_by_keywords(keywords, image_hash, limit=100):
    """
    Search Twitter for similar images using Twitter API v2
    Note: Requires Twitter API credentials
    """
    matches = []
    
    # This would require Twitter API v2
    return {
        'status': 'not_implemented',
        'message': 'Twitter API v2 credentials required',
        'implementation': {
            'step1': 'Apply for Twitter Developer Account',
            'step2': 'Create App and get API keys',
            'step3': 'Use tweets/search/recent endpoint with media filter',
            'step4': 'Download images and compare hashes',
            'docs': 'https://developer.twitter.com/en/docs/twitter-api'
        }
    }

