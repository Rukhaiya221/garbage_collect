# Smart Waste Management System

An intelligent waste management platform built with **Django (Python)** and **Google Maps API** for real-time tracking, citizen reporting, and driver route management.

## Features

### Admin Portal
- Register and login
- Dashboard with statistics (pending, assigned, in-progress, completed reports)
- View all garbage collection points on Google Maps
- View citizen reports with phone numbers
- Track report locations on the map
- Assign drivers by entering their phone number
- Update report status (pending, assigned, in progress, completed)

### Driver Portal
- Register and login with phone number
- View assigned collection tasks
- Live GPS tracking on Google Maps (your location + task markers)
- See pending (red) vs completed (green) areas
- Navigate to collection points via Google Maps
- Update task status (start collection, mark completed)

### Citizen Portal
- Enter with phone number only (no registration required)
- Report garbage issues with address and description
- Address auto-locates on Google Maps
- Track report status and see assigned driver phone number

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Google Maps API Key

Maps will not work until you add a Google Maps API key. Follow these steps:

#### Step 1 — Create a Google Cloud account
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Sign in with your Google account
3. Click **Select a project** → **New Project** → name it (e.g. `waste-management`) → **Create**

#### Step 2 — Enable billing (required, but free tier covers dev use)
1. Go to **Billing** in the left menu and link a billing account
2. Google gives **$200 free credit per month** — more than enough for testing

#### Step 3 — Enable the required APIs
1. Go to **APIs & Services** → **Library**
2. Search and enable each of these:
   - **Maps JavaScript API**
   - **Geocoding API**

#### Step 4 — Create an API key
1. Go to **APIs & Services** → **Credentials**
2. Click **+ Create Credentials** → **API key**
3. Copy the key (looks like `AIzaSyBxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)

#### Step 5 — Put the key in your project

**Option A — Directly in settings (easiest for local dev)**

Open `garbage_collect/settings.py` and change this line:

```python
GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', '')  # paste key inside quotes
```

To:

```python
GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY', 'AIzaSy...paste-your-key-here')
```

**Option B — Environment variable (recommended)**

```powershell
# Windows PowerShell — run before starting the server
$env:GOOGLE_MAPS_API_KEY="AIzaSy...paste-your-key-here"
python manage.py runserver
```

#### Step 6 — Restart the server

After adding the key, stop the server (`Ctrl+C`) and run again:

```bash
python manage.py runserver
```

The map should now appear on the citizen report page, admin dashboard, and driver dashboard.

### 3. Run migrations and seed data

```bash
python manage.py migrate
python manage.py seed_data
```

### 4. Start the server

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

## Usage Flow

1. **Citizen** enters phone number → reports uncollected garbage with address
2. **Admin** logs in → sees report on dashboard map → assigns driver by phone number
3. **Driver** logs in → sees assigned tasks on map → navigates and collects → marks as completed
4. **Citizen** checks dashboard → sees status update and assigned driver contact

## Project Structure

```
garbage_collect/
├── garb/                    # Main application
│   ├── models.py            # UserProfile, CollectionPoint, CitizenReport
│   ├── views.py             # All portal views
│   ├── forms.py             # Registration and report forms
│   ├── urls.py              # URL routing
│   └── templates/garb/      # HTML templates with Google Maps
├── garbage_collect/         # Django project settings
├── manage.py
└── requirements.txt
```

## Demo Collection Points

The `seed_data` command creates sample collection points in Delhi, India. You can add more via Django admin at `/django-admin/`.
