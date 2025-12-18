# APP1 - Simple Schedule (Medication Schedule)

## Purpose
A simple Flask web application for tracking:
- Medications (title, dosage, Rx number, pills per prescription, provider instructions, etc.)
- Medication schedule entries (date/time + Taken/Skipped/Missed)
- Medical provider and insurance profile details

This is **APP1** of a 3-app Capstone set that will be presented together on Render.com.

## Key Features
- Dashboard (`/`) shows medication list + provider instructions + recent schedule entries
- Medications management (`/medications`)
- Schedule logging (`/schedule`) with HTML5 date/time picker (`datetime-local`)
- JSON storage (no database) saved under `/data`
- Future integration points via APIs:
  - `/api/medications`
  - `/api/schedule`
  - `/api/profile`
- Bootswatch **Vapor** theme + Bootstrap navbar CDN
- No login/authentication (intentionally simple)

## Data Storage (JSON)
The app persists data in:
- `data/medications.json`
- `data/schedule.json`
- `data/profile.json`

## How ChatGPT Was Used
ChatGPT was used to assist in:
- Designing the folder structure and Flask route layout
- Generating starter Flask code, HTML templates, and JSON storage helpers
- Producing Render.com deployment commands and novice-friendly GitHub/VS Code setup steps

## Local Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
