def dashboard_reverse_image_search(request):
	result = None
	if request.method == 'POST' and request.FILES.get('image'):
		image = request.FILES['image']
		fs = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'reverse_search'))
		filename = fs.save(image.name, image)
		image_path = os.path.join(settings.MEDIA_ROOT, 'reverse_search', filename)
		result = perform_reverse_image_search(image_path)
		return render(request, 'dashboard/reverse_image_result.html', {'result': result})
	return render(request, 'dashboard/reverse_image_search.html', {'result': result})

from django.shortcuts import render, redirect
from django.core.files.storage import FileSystemStorage
from django.conf import settings

import os
import requests
from bs4 import BeautifulSoup

# Placeholder for actual reverse image search logic

# Google Images reverse search using BeautifulSoup (scraping)
def perform_reverse_image_search(image_path):
	if not image_path:
		return {
			'originator': 'Unknown',
			'first_posted': 'Unknown',
			'results': []
		}
	search_url = 'https://www.google.com/searchbyimage/upload'
	multipart = {
		'encoded_image': (os.path.basename(image_path), open(image_path, 'rb')),
		'image_content': ''
	}
	headers = {
		'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
	}
	try:
		response = requests.post(search_url, files=multipart, allow_redirects=False, headers=headers)
		if 'Location' in response.headers:
			fetch_url = response.headers['Location']
			res = requests.get(fetch_url, headers=headers)
			soup = BeautifulSoup(res.text, 'html.parser')
			# Best guess
			best_guess = soup.find('div', attrs={'class': 'r5a77d'})
			# Extract search results (titles and links)
			results = []
			for g in soup.find_all('div', class_='g'):
				link = g.find('a', href=True)
				title = g.find('h3')
				if link and title:
					results.append({'title': title.text, 'url': link['href']})
			# Fallback: also extract all <a> tags with hrefs
			if not results:
				for a in soup.find_all('a', href=True):
					if a.text and a['href'].startswith('http'):
						results.append({'title': a.text, 'url': a['href']})
			return {
				'originator': best_guess.text if best_guess else 'Unknown',
				'first_posted': 'Unknown',
				'results': results[:10] if results else [],
			}
	except Exception as e:
		print('Reverse search error:', e)
	return {
		'originator': 'Unknown',
		'first_posted': 'Unknown',
		'results': []
	}


def upload_image(request):
	if request.method == 'POST' and request.FILES.get('image'):
		image = request.FILES['image']
		fs = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'reverse_search'))
		filename = fs.save(image.name, image)
		image_path = os.path.join(settings.MEDIA_ROOT, 'reverse_search', filename)
		request.session['reverse_image_path'] = image_path
		return redirect('reverse_result')
	return render(request, 'reverse_image_search/upload.html')


def search_result(request):
	image_path = request.session.get('reverse_image_path')
	result = perform_reverse_image_search(image_path)
	return render(request, 'reverse_image_search/result.html', {'result': result})

# Create your views here.
