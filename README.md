# ProofLayer (Working MVP App)

This repository now includes a working web app for ProofLayer, focused on turning field tasks into verifiable proof certificates.

## What the app does
- Create field tasks (title, assignee, expected location, notes)
- Capture proof for a task using:
  - live camera capture (device/browser supported)
  - geolocation (lat/lng + accuracy)
  - verifier notes
- Generate a tamper-evident SHA-256 proof hash
- View a Proof Certificate page with the captured evidence

## Quick start
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app/app.py
```

Open: `http://127.0.0.1:5000`

## Project structure
- `app/app.py` - Flask app, routes, SQLite setup, proof hashing
- `app/templates/` - HTML templates for dashboard, proof capture, certificate
- `app/static/` - styles + client-side geolocation logic
- `app/uploads/` - uploaded evidence files (runtime)
- `PROOFLAYER_MODEL.md` - business strategy blueprint
- `IMPLEMENTATION_PLAN.md` - implementation/architecture blueprint

## Notes
- This is an MVP implementation for rapid validation and demos.
- Data is stored in local SQLite (`app/prooflayer.db`).
- For production, move to managed DB/object storage, stronger auth, and full security hardening.
