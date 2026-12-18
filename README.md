# Cloud-Based Blood Donor Directory

Mini project for Cloud Computing (M23BCS505B), VTU, MIT Mysore, 2026-27.
By Nisha K S (4MH24CA034). Guide: Dr. Raghavendra K.

A Flask + SQLite web app, deployed on an Ubuntu VM in OpenStack, to filter
blood donors by blood group and location and to update their availability.
All names and phone numbers are fictional.

## Files
- `app.py` - Flask application (routes, SQLite access, dashboard template)
- `test_app.py` - automated checks for filters, update, invalid input, health route
- `requirements.txt` - Python dependency (Flask)

## Run
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```
Open `http://<VM_IP>:5000`. `donors.db` is created on first start with 15 donors.

## Test (on a fresh database)
```bash
python3 test_app.py
```

## Routes
| Method and path | Purpose |
| --- | --- |
| GET / | Dashboard with filters |
| POST /update/<id> | Change donor availability |
| GET /api/health | Health check |

## Limitations
No login, no CSRF protection, single VM. Use only inside the authorized lab network.
