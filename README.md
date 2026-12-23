# Vehicle Parking Management System

A multi-user web app for managing parking lots: admins create lots and spots, and users reserve a spot, park, and pay by the hour. Built with a Flask REST API, a Vue 3 single-page frontend, and Celery + Redis for background jobs.

<!-- Add 2–3 screenshots here: admin dashboard, user dashboard, summary charts -->

## Features

**Admin**
- Create, edit and deactivate parking lots; add or remove spots in a lot
- See every spot's live status and the reservation behind it
- Search users, lots and reservations
- Summary dashboards (Chart.js) for lot occupancy and usage

**User**
- Register, log in and edit profile
- Reserve an available spot, then release it when leaving
- Fees calculated automatically: lot's hourly price × hours parked (rounded up)
- Reservation history with summary charts
- Export reservation history to CSV, generated in the background and sent by e-mail

**Background jobs (Celery + Redis)**
- Daily reminder e-mail at 18:30 for users without an active reservation
- Monthly activity report e-mailed on the 1st of each month
- On-demand CSV export of a user's reservations

**Performance and security**
- JWT authentication (Flask-JWT-Extended) with role-based access for admin and user endpoints
- Redis caching of frequent read endpoints, keyed per user
- Secrets and credentials loaded from environment variables

## Tech stack

| Layer | Technologies |
| --- | --- |
| Backend | Python, Flask, Flask-SQLAlchemy, Flask-Security, Flask-JWT-Extended, Flask-Caching |
| Background jobs | Celery (worker + beat), Redis |
| Database | SQLite |
| Frontend | Vue 3, Vue Router, Pinia, Chart.js (vue-chartjs), Vite |

## Getting started

### Prerequisites
- Python 3.12, Node.js 20+
- Redis running on `localhost:6379` (on Windows, use WSL, Docker or Memurai)

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env       # macOS/Linux: cp .env.example .env
```

Fill in `.env`:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY`, `SECURITY_PASSWORD_SALT`, `JWT_SECRET_KEY` | Random strings, e.g. `python -c "import secrets; print(secrets.token_hex(32))"` |
| `MAIL_USERNAME`, `VEHPARK_PASS` | Gmail address and app password used to send e-mails |
| `ADMIN_PASSWORD` | Password for the admin account created on first run |

Run the API (serves on `http://localhost:5000`):

```bash
python app.py
```

In two more terminals, start Celery from the `backend` folder:

```bash
celery -A app.celery worker --loglevel=info --pool=solo
celery -A app.celery beat --loglevel=info
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (usually `http://localhost:5173`). The admin account is `admin@vehicleapptest.com` with the password set in `ADMIN_PASSWORD`.

## Project context

Built as the project for the Modern Application Development II course in the IIT Madras BS in Data Science and Applications programme.
