# Smart Traffic Helmet Violation Detection System

> AI-powered real-time traffic monitoring platform for automatic helmet violation detection.

## Features

- 🎥 **Live Camera Feed** — Simulated real-time video with bounding box overlays
- 🪖 **Helmet Detection** — AI model (YOLOv8 architecture) detects violations automatically  
- 🔢 **ANPR / OCR** — Automatic Number Plate Recognition with Indian format support
- 📊 **Analytics Dashboard** — KPI cards, hourly bar charts, violation type breakdown
- 📺 **Awareness Display** — Public screen mode cycling through recent violators
- ⚠️ **Repeat Offender Tracking** — Flags vehicles with ≥3 violations
- 🗄️ **SQLite Database** — All violations stored with full metadata

---

## Quick Start

### 1. Backend (Flask API)

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Backend runs at: **http://localhost:5000**

### 2. Frontend (React Dashboard)

```bash
cd frontend
npm install
npm run dev
```

Dashboard runs at: **http://localhost:5173**

---

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/violations` | GET | Paginated violations list |
| `/api/violations/<id>` | GET | Single violation detail |
| `/api/violations/<id>` | DELETE | Remove record |
| `/api/feed/latest` | GET | Latest 15 events |
| `/api/feed/status` | GET | Simulation status |
| `/api/stats` | GET | Summary statistics |
| `/static/violation_images/<fn>` | GET | Serve captured frames |

---

## Architecture

```
Traffic Camera (simulated)
         ↓
  Frame Extraction
         ↓
  Image Preprocessing (OpenCV)
         ↓
  Helmet Detection (YOLOv8 / simulation)
         ↓
  Violation Analysis
         ↓
  Number Plate Detection
         ↓
  OCR Recognition (EasyOCR)
         ↓
  SQLite Database
         ↓
  React Dashboard / Authority Alert
```

## Tech Stack

| Layer | Technology |
|---|---|
| AI Detection | YOLOv8 (simulation mode) |
| Computer Vision | OpenCV, NumPy |
| OCR | EasyOCR (simulation fallback) |
| Image Generation | Pillow (PIL) |
| Backend | Python Flask + Flask-CORS |
| Database | SQLite (auto-created) |
| Frontend | React 18 + Vite |
| Charts | Pure SVG (no library) |

## Project Structure

```
Cousor/
├── backend/
│   ├── app.py                    # Flask entry point
│   ├── config.py                 # Configuration
│   ├── requirements.txt
│   ├── database/models.py        # SQLite schema & queries
│   ├── modules/
│   │   ├── preprocessor.py       # Image preprocessing
│   │   ├── helmet_detector.py    # YOLOv8 detection
│   │   ├── violation_analyzer.py # Violation rules engine
│   │   ├── plate_detector.py     # ANPR plate detection
│   │   ├── ocr_module.py         # OCR text extraction
│   │   └── violation_tracker.py  # Repeat offender tracking
│   ├── simulator/
│   │   └── traffic_simulator.py  # Demo data generator
│   ├── routes/
│   │   ├── violations.py
│   │   ├── feed.py
│   │   └── stats.py
│   └── static/violation_images/  # Captured frames
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── index.css
    │   └── components/
    │       ├── LiveFeed.jsx
    │       ├── ViolationsTable.jsx
    │       ├── StatsPanel.jsx
    │       └── AwarenessDisplay.jsx
    └── vite.config.js
```
