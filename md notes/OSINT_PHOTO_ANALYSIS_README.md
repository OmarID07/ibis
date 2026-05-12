# OSINT Photo Analysis Feature

## Overview
The OSINT Photo Analysis module provides advanced image intelligence capabilities including AI-generated image detection and reverse image search across social media platforms.

## Features

### 1. AI Image Detection
Detects whether an uploaded image is AI-generated or real using multiple analysis methods:

- **EXIF Metadata Analysis**: Checks for AI generation software signatures
- **Noise Pattern Analysis**: Examines digital noise characteristics
- **Frequency Domain Analysis**: FFT-based artifact detection
- **Edge Sharpness Analysis**: Detects unnatural edge patterns
- **Color Distribution Analysis**: Identifies unusual color patterns
- **Compression Artifacts**: Analyzes compression patterns

**Confidence Scoring**: Results include a 0-100% confidence score:
- 0-30%: Real Image
- 31-69%: Uncertain
- 70-100%: AI Generated

### 2. Reverse Image Search
Searches for image occurrences across multiple platforms:

**Search Engines Supported**:
- Google Images
- Yandex Images
- TinEye
- Bing Visual Search
- Social Catfish
- PimEyes

**Social Media Platforms**:
- Facebook
- Instagram
- Twitter/X
- Pinterest
- LinkedIn
- TikTok
- Reddit
- YouTube

### 3. Combined Analysis
Runs both AI detection and reverse image search in a single operation, providing comprehensive image intelligence.

## Installation

### Required Dependencies
```bash
pip install opencv-python>=4.9.0
pip install numpy>=1.26.4
pip install imagehash>=4.3.1
pip install pillow>=10.2.0
pip install beautifulsoup4>=4.12.3
```

### Database Migration
```bash
python manage.py makemigrations osint
python manage.py migrate osint
```

## Usage

### Access Points
1. **OSINT Dashboard**: Navigate to `/osint/` and click "Photo Analysis"
2. **Direct URLs**:
   - AI Detection: `/osint/detect-ai/`
   - Reverse Search: `/osint/reverse-search/`
   - Combined Analysis: `/osint/combined-analysis/`

### Uploading Images
1. Click on the upload area or drag & drop an image
2. Supported formats: JPG, PNG, GIF, BMP, WebP
3. Click "Analyze" or "Search" to process

### Viewing Results
- Results are displayed on a detailed results page
- AI Detection shows confidence score and indicators
- Reverse search provides links to search engines
- All analyses are saved in history

## Technical Details

### Image Analysis Algorithms

#### AI Detection Process
1. **Load Image**: Using PIL/OpenCV
2. **Extract Metadata**: EXIF data analysis
3. **Calculate Hash**: perceptual hashing for duplicates
4. **Statistical Analysis**:
   - Noise variance calculation
   - FFT frequency domain analysis
   - Canny edge detection
   - Color histogram analysis
5. **Score Calculation**: Weighted scoring based on indicators

#### Reverse Search Process
1. **Image Upload**: Store image securely
2. **Hash Generation**: Create image fingerprint
3. **Search URL Generation**: Create links for manual upload to search engines
4. **API Integration** (Future): Automated searches via APIs

### Database Schema

**PhotoAnalysis Model**:
```python
- user: ForeignKey to User
- photo: ImageField
- original_filename: CharField
- ai_detection_status: CharField (choices)
- ai_confidence_score: FloatField
- ai_detection_details: JSONField
- reverse_search_results: JSONField
- social_media_matches: JSONField
- image_hash: CharField
- exif_data: JSONField
- image_metadata: JSONField
- analysis_completed: BooleanField
- analysis_error: TextField
- timestamp: DateTimeField
- updated_at: DateTimeField
```

## Security Considerations

1. **File Upload Validation**: Only image files accepted
2. **File Size Limits**: Configurable in Django settings
3. **Path Sanitization**: Secure file storage paths
4. **User Isolation**: Users can only access their own analyses
5. **CSRF Protection**: All forms protected

## Future Enhancements

1. **API Integrations**:
   - Google Vision API
   - TinEye API
   - Social media APIs

2. **Advanced AI Detection**:
   - Deep learning models (CNN-based)
   - GAN fingerprint detection
   - Artifact frequency analysis

3. **Batch Processing**:
   - Multiple image upload
   - Bulk analysis

4. **Enhanced Reporting**:
   - PDF export
   - Detailed forensic reports

5. **Real-time Monitoring**:
   - Automated periodic searches
   - Alert system for new matches

## Troubleshooting

### Common Issues

**ModuleNotFoundError: No module named 'cv2'**
```bash
pip install opencv-python
```

**Image Upload Fails**
- Check MEDIA_ROOT and MEDIA_URL settings
- Verify media/osint_photos/ directory exists
- Check file permissions

**Analysis Takes Too Long**
- Large images are processed slower
- Consider resizing images before analysis
- Reduce analysis complexity in settings

### Debug Mode
Enable Django debug mode to see detailed error messages:
```python
DEBUG = True  # In settings.py
```

## API Documentation

### Views
- `photo_analysis_dashboard`: Display recent analyses
- `detect_ai_image`: AI detection upload and analysis
- `reverse_image_search`: Reverse search upload
- `combined_photo_analysis`: Combined analysis
- `photo_detail`: View detailed results
- `delete_photo_analysis`: Delete analysis record

### URL Patterns
```python
/osint/photo-analysis/          # Dashboard
/osint/detect-ai/               # AI detection
/osint/reverse-search/          # Reverse search
/osint/combined-analysis/       # Combined
/osint/photo/<id>/             # View results
/osint/photo/delete/<id>/      # Delete
```

## Performance

- **Analysis Speed**: 2-5 seconds per image
- **Storage**: ~500KB per analyzed image (varies)
- **Database**: Optimized queries with indexes
- **Caching**: Results cached in database

## License
This module is part of the KDF GEOINT platform.

## Support
For issues or questions, contact the development team.
