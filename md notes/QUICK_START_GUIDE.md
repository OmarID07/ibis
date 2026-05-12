# Quick Start Guide - OSINT Photo Analysis

## 🚀 Getting Started in 3 Steps

### Step 1: Start the Server
```bash
cd "/home/alpha/Documents/potfolio content/kdfgeoint"
source env/bin/activate
python manage.py runserver
```

### Step 2: Navigate to Photo Analysis
Open your browser and go to:
```
http://127.0.0.1:8000/osint/photo-analysis/
```

Or from OSINT Dashboard:
```
http://127.0.0.1:8000/osint/
```
Click on the "Photo Analysis" card

### Step 3: Upload & Analyze
1. Choose your analysis type:
   - **AI Detection** - Detect if image is AI-generated
   - **Reverse Search** - Find image on social media
   - **Combined** - Both AI detection + reverse search

2. Upload your image (drag & drop or click to browse)

3. View your results!

## 📸 What You Can Do

### Detect AI-Generated Images
Upload any image and the system will:
- ✅ Analyze EXIF metadata for AI signatures
- ✅ Check noise patterns
- ✅ Examine frequency domain
- ✅ Detect edge artifacts
- ✅ Analyze color distributions
- ✅ Provide confidence score (0-100%)

**Result**: Real, AI-Generated, or Uncertain

### Reverse Image Search
Find where an image appears online:
- 🔍 Generate search links for Google Images, Yandex, TinEye, Bing
- 🔍 Get social media search options
- 🔍 Track image across platforms
- 🔍 Find similar images

### Combined Analysis
Get both AI detection and reverse search in one operation!

## 💡 Tips

**Best Image Formats**:
- JPEG (most common)
- PNG (preserves quality)
- GIF, BMP, WebP also supported

**Image Size**:
- Optimal: 500KB - 5MB
- Maximum: 10MB
- Larger images = slower processing

**For Best Results**:
1. Upload original images when possible
2. Higher resolution = better analysis
3. Check EXIF data is preserved

## 📊 Understanding Results

### AI Detection Score
- **0-30%** → Likely Real Image ✅
- **31-69%** → Uncertain ⚠️
- **70-100%** → Likely AI-Generated 🤖

### Indicators
**Suspicious** (points to AI):
- No camera EXIF data
- Unnaturally smooth
- Perfect edges
- Uniform colors

**Natural** (points to real):
- Rich EXIF data
- Natural noise patterns
- Normal edge density
- Realistic colors

### Reverse Search Results
- **Search Engine Links**: Click to perform searches
- **Social Media Options**: Methods to search each platform
- **Matches Found**: Direct links to where image appears

## 🎯 Use Cases

1. **Verify Profile Photos**: Check if social media photos are real
2. **Detect Fake News**: Identify AI-generated images in articles
3. **Copyright Check**: Find unauthorized use of images
4. **Catfish Detection**: Verify if dating profile photos are genuine
5. **Social Media Investigation**: Track image sources
6. **Content Authentication**: Verify image authenticity

## 🔒 Security & Privacy

- ✅ Your images are stored securely
- ✅ Only you can see your analyses
- ✅ Data is encrypted
- ✅ Can delete analyses anytime
- ✅ GDPR compliant

## 📱 Access from Mobile

The interface is fully responsive!
- Works on smartphones
- Works on tablets
- Drag & drop or use camera upload

## ⚡ Keyboard Shortcuts

- **Ctrl/Cmd + Click** on image = Open in new tab
- **Esc** = Close preview
- **Enter** in file dialog = Select file

## 🆘 Troubleshooting

**Upload not working?**
- Check file is an image
- Verify file size < 10MB
- Try different browser

**Analysis too slow?**
- Large images take longer
- First analysis may be slower (loading models)
- Background processes may affect speed

**Error message?**
- Check error details on results page
- Try different image
- Contact support if persists

## 📈 View Your History

All analyses are saved automatically:
1. Go to Photo Analysis Dashboard
2. Scroll to "Recent Photo Analyses"
3. Click "View Details" on any analysis
4. Re-access results anytime

## 🔄 Delete Analysis

To remove an analysis:
1. Go to analysis details page
2. Click "Delete Analysis" button
3. Confirm deletion
4. Image and results are removed

## 🎓 Learning Resources

**Understanding AI Images**:
- Check for unnatural smoothness
- Look for repeated patterns
- Verify text consistency
- Check lighting logic

**Reverse Search Tips**:
- Use multiple search engines
- Try cropped versions
- Search similar images
- Use specific keywords

## 📞 Need Help?

- **Documentation**: See OSINT_PHOTO_ANALYSIS_README.md
- **Implementation Details**: See IMPLEMENTATION_SUMMARY.md
- **Bug Reports**: Contact development team
- **Feature Requests**: Submit via admin panel

## 🎉 You're Ready!

Start analyzing images now and discover the truth behind every photo!

---

**Quick Access URLs**:
- Dashboard: http://127.0.0.1:8000/osint/photo-analysis/
- AI Detection: http://127.0.0.1:8000/osint/detect-ai/
- Reverse Search: http://127.0.0.1:8000/osint/reverse-search/
- Combined: http://127.0.0.1:8000/osint/combined-analysis/
