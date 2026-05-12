# Green Garden TV and Radio

Professional Django app for managing live TV and radio streaming, shows, hosts, scheduling, and contact requests.

## Features

✅ **Live Streams**
- TV and radio stream management
- Embed HLS/MP3/etc streams
- Poster images and descriptions
- Active/inactive toggles

✅ **Shows & Episodes**
- Create shows with categories
- Add episodes with air dates
- Link hosts to shows
- Cover images

✅ **Hosts & Presenters**
- Host profiles with photos and bios
- Social media links (Facebook, Instagram, Twitter)
- Email contact

✅ **Program Schedule**
- Weekly schedule by day and time
- Show assignments
- Notes for each slot

✅ **Contact Requests**
- Public contact form
- Email, phone, message fields
- Admin panel management

## Usage

### Admin Panel
1. Go to `/admin/`
2. Add streams, shows, hosts, and schedule entries
3. Contact messages appear automatically

### Public Page
- Visit: `/green-garden/`
- View live streams
- Browse shows and hosts
- Check the schedule
- Submit contact requests

## Models

- **Stream**: TV/Radio streams with URLs
- **Host**: Presenters with profiles
- **Show**: Programs with categories
- **Episode**: Individual show episodes
- **Schedule**: Weekly programming schedule
- **ContactMessage**: Public contact form submissions

## Customization

Edit stream URLs in Django admin or update the placeholder URLs in `views.py`.

## Navigation

The app is accessible from the sidebar under "Intelligence Tools" → "Green Garden TV & Radio" 📡
