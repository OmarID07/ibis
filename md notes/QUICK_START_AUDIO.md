# 🎵 Audio Recognition - Quick Start (2 Minutes!)

## Step 1: Get FREE API Key

Go to **https://audd.io/** and sign up (takes 1 minute)
- Free tier: **15,000 recognitions/month**
- No credit card required
- Instant activation

## Step 2: Set Your API Key

### Linux/Mac:
```bash
export AUDD_API_TOKEN="your_token_from_audd_io"
```

### Or create `.env` file:
```bash
echo 'AUDD_API_TOKEN=your_token_here' > .env
```

## Step 3: Test It Works

```bash
python test_audio_apis.py
```

Should show:
```
✅ AudD         Working
✅ AcoustID     Working  
✅ 2/5 APIs configured
```

## Step 4: Start the App

```bash
python manage.py runserver
```

## Step 5: Recognize Music! 🎶

1. Open: **http://127.0.0.1:8000/audio/**
2. Click the **🎤 microphone button**
3. **Play any music** near your computer
4. Wait **5-10 seconds**
5. **Get instant results!** ✨

## What You'll See

- 🎨 Album artwork
- 🎵 Song title & artist
- 📀 Album name
- 🎭 Genre & release date
- 🔗 Links to Spotify, YouTube, Apple Music
- 📊 Recognition confidence %

## Tips for Best Results

✅ **Record 5-10 seconds** (not just 2-3)  
✅ **Clear audio** (reduce background noise)  
✅ **Try popular songs** first  
✅ **Check browser console** (F12) if issues  

## No API Key? No Problem!

The app also uses **AcoustID** which is:
- ✅ Completely FREE
- ✅ No signup needed
- ✅ Unlimited recognitions
- ⚠️ 75% accuracy (vs 90% with AudD)

Just skip Step 1-2 and it will work with AcoustID only!

## Troubleshooting

**"No match found"**
- Record longer (10 seconds minimum)
- Try popular mainstream music
- Check API key is set: `echo $AUDD_API_TOKEN`

**"Could not access microphone"**
- Click "Allow" in browser
- Check browser permissions

**"API error"**
- Run: `python test_audio_apis.py`
- Check internet connection
- Verify API key is correct

## Want Better Results?

See [AUDIO_API_SETUP.md](AUDIO_API_SETUP.md) for:
- Shazam API (95% accuracy)
- ACRCloud (99% accuracy)
- Spotify integration
- YouTube integration

---

**That's it! You're ready to recognize music like Shazam! 🎉**
