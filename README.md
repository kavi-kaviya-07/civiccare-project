# CivicCare — Smart Civic Complaint Management System

A full-stack web application for managing civic complaints with **3 role-based dashboards** (Citizen, Admin, Field Worker).

## Tech Stack
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Backend**: Python 3 + Flask
- **Database**: MySQL
- **Maps**: Leaflet.js (OpenStreetMap)
- **Charts**: Chart.js

## Features
- 🔐 Role-based authentication (Citizen / Admin / Field Worker)
- 📝 Submit complaints with voice input, image upload & GPS location
- 📊 Admin dashboard with charts, analytics & heatmap
- 👷 Field worker task management with map view & resolution proof
- 🔔 Notification system
- ⭐ Citizen feedback & star rating
- 🗺️ Interactive maps with Leaflet
- 📈 Department performance analytics

## Setup Instructions

### Prerequisites
- Python 3.8+
- MySQL 5.7+ or 8.0+
- pip (Python package manager)

### Step 1: Install Python Dependencies
```bash
cd civiccare
pip install -r requirements.txt
```

### Step 2: Create MySQL Database
```bash
mysql -u root -p < schema.sql
```

### Step 3: Configure Database Connection
Edit `app.py` lines 16-19 with your MySQL credentials:
```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'your_password'
app.config['MYSQL_DB'] = 'civiccare'
```
Also update the same credentials in `setup_db.py` (lines 7-10).

### Step 4: Seed Database with Demo Data
```bash
python setup_db.py
```

### Step 5: Run the Application
```bash
python app.py
```
Open `http://localhost:5000` in your browser.

## Demo Login Credentials
| Role | Email | Password |
|------|-------|----------|
| Citizen | citizen@civiccare.com | password123 |
| Admin | admin@civiccare.com | password123 |
| Field Worker | worker@civiccare.com | password123 |

## Project Structure
```
civiccare/
├── app.py                  # Flask backend (all routes)
├── schema.sql              # MySQL database schema
├── setup_db.py             # Database seeder script
├── requirements.txt        # Python dependencies
├── README.md               # This file
├── static/
│   ├── css/
│   │   └── style.css       # All styles
│   ├── uploads/            # Uploaded images (auto-created)
│   └── images/             # Static images
└── templates/
    ├── base.html            # HTML base template
    ├── layout.html          # Sidebar + topbar layout
    ├── login.html           # Login page
    ├── citizen/
    │   ├── dashboard.html   # Citizen home
    │   ├── submit.html      # Submit complaint form
    │   ├── my_complaints.html # Track complaints
    │   ├── feed.html        # Public complaint feed
    │   └── notifications.html
    ├── admin/
    │   ├── dashboard.html   # Admin overview with charts
    │   ├── complaints.html  # Manage all complaints
    │   ├── escalations.html # Critical complaints
    │   ├── analytics.html   # Charts & stats
    │   └── heatmap.html     # Map-based density view
    └── fieldworker/
        ├── dashboard.html   # Worker assignments
        ├── tasks.html       # Filtered task list
        ├── complaint_detail.html # Resolve complaints
        └── map.html         # Map view of tasks
```

## Pages Overview

### Citizen Portal
- **Dashboard**: Stats overview, quick actions, recent complaints
- **Submit Complaint**: Voice input, image upload, GPS location
- **My Complaints**: Track status with progress bar, feedback system
- **Public Feed**: List + map view of all complaints
- **Notifications**: Real-time status updates

### Admin Panel
- **Dashboard**: Stats, department performance bar chart, status pie chart, department table
- **All Complaints**: Search, filter, assign workers, update status
- **Escalations**: Critical unresolved complaints
- **Analytics**: Department performance, status distribution, area-wise charts
- **Heat Map**: Interactive Leaflet map with complaint density bars

### Field Worker Portal
- **Dashboard**: Assigned stats, complaint list
- **Assigned Tasks**: Filterable task list
- **Complaint Detail**: Full details, directions link, resolution image upload
- **Map View**: All assigned tasks on Leaflet map
