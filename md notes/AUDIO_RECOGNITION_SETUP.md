# Audio Recognition API Setup Guide

## 🎵 Current Status
Your audio recognition system is configured but needs proper API keys to work effectively.

### ✅ Already Configured:
- Shazam RapidAPI Key: `676fa5682cmsh5e3768c2bfdbfeep1f837bjsn70712459a2bd`
- YouTube API Key: `AIzaSyC9XL3ZjWddXya6X_ly_JFgPBMCWnIVV2o`

### ⚠️ Needs Setup:
- **AudD API Token**: Currently using 'test' token (limited/demo only)

---

## 🔑 Get Free AudD API Key (RECOMMENDED - 15,000 requests/month)

1. **Sign up at AudD.io**
   ```
   https://dashboard.audd.io/
   ```

2. **Create free account** (No credit card required)
   - Click "Sign Up"
   - Verify your email
   - Free tier: 15,000 recognitions/month

3. **Get your API token**
   - Login to dashboard
   - Copy your API token from the dashboard

4. **Configure in Django**
   
   **Option A: Environment Variable (Recommended)**
   ```bash
   export AUDD_API_TOKEN="your_actual_token_here"
   ```
   
   Then restart Django server:
   ```bash
   cd "/home/alpha/Documents/potfolio content/kdfgeoint"
   source env/bin/activate
   python manage.py runserver 0.0.0.0:8000
   ```

   **Option B: Direct in settings.py**
   Edit `kdfgeoint/settings.py` line 41:
   ```python
   AUDD_API_TOKEN = 'your_actual_token_here'
   ```

---

## 🎸 Alternative: Use Shazam API (Already Configured!)

Your Shazam RapidAPI key is already set up. Let me verify it's working:

### Test Shazam API:
```bash
cd "/home/alpha/Documents/potfolio content/kdfgeoint"
source env/bin/activate
python -c "
import requests
import base64

# Test Shazam API
url = 'https://shazam.p.rapidapi.com/songs/v2/detect'
headers = {
    'X-RapidAPI-Key': '676fa5682cmsh5e3768c2bfdbfeep1f837bjsn70712459a2bd',
    'X-RapidAPI-Host': 'shazam.p.rapidapi.com',
    'Content-Type': 'text/plain'
}

# Test with sample audio (you'll need actual audio)
response = requests.post(url, headers=headers, data='')
print('Shazam API Status:', response.status_code)
print('Response:', response.json() if response.status_code == 200 else response.text)
"
```

---

## 🆓 Free API Options Comparison

| Service | Free Tier | Best For |
|---------|-----------|----------|
| **AudD.io** | 15,000/month | Best accuracy, metadata |
| **Shazam RapidAPI** | 500/month | Popular music |
| **ACRCloud** | 2,000/day | High volume |
| **AcoustID** | Unlimited | Open source music |

---

## 🐛 Troubleshooting

### "No Match Found"
1. **Check API Key**: Make sure you're not using 'test' token
2. **Check Audio Quality**: 
   - Record at least 10 seconds
   - Clear audio with minimal background noise
   - Music should be playing clearly
3. **Try Different Music**: Test with popular mainstream songs first
4. **Check API Limits**: Your monthly quota might be exceeded

### "API Error"
1. **Restart Django server** after changing API keys
2. **Check API key validity**: Login to API dashboard
3. **Check network connection**: Ensure server can access external APIs

### "CSRF Token Error"
- Already fixed with `@csrf_exempt` decorator

---

## 🚀 Quick Start Commands

### Set API Key and Restart Server:
```bash
cd "/home/alpha/Documents/potfolio content/kdfgeoint"
source env/bin/activate
export AUDD_API_TOKEN="your_token_here"
python manage.py runserver 0.0.0.0:8000
```

### Test Audio Recognition:
1. Navigate to: http://localhost:8000/audio/
2. Click the glowing music icon
3. Let it record 10 seconds of music
4. Check results!

---

## 📊 Monitor API Usage

### AudD.io Dashboard:
```
https://dashboard.audd.io/
```
- View remaining requests
- Monitor usage statistics
- Upgrade if needed

### RapidAPI Dashboard:
```
https://rapidapi.com/developer/billing
```
- Check Shazam API usage
- View quota limits

---

## 🎯 Next Steps

1. ✅ Get AudD API token (5 minutes)
2. ✅ Configure token as shown above
3. ✅ Restart Django server
4. ✅ Test with a popular song
5. ✅ Check dashboard for saved tracks

Your system is ready - just needs a real API key! 🎵
