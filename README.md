# Polymarket Senate Betting DB — Web App

A Flask app for viewing, filtering, adding, editing, and deleting Trade
records, plus a live analytics page mirroring the NetDirection queries
from Milestone 2.

## Setup

```bash
pip install -r requirements.txt
```

## Running against your real Railway database

Set one environment variable before starting the app — do NOT hardcode
your password into any file:

```bash
export DATABASE_URL="mysql+pymysql://root:YOUR_PASSWORD@hayabusa.proxy.rlwy.net:45809/Polymarket"
python app.py
```

Then visit http://127.0.0.1:5000

## Running locally without touching Railway (safe to experiment)

Just run it with no DATABASE_URL set — it'll create a throwaway
`instance/local_test.db` SQLite file instead:

```bash
python app.py
```

## Pages

- `/` — list of races
- `/trades` — filterable trade list (by race, buy/sell)
- `/trades/add` — form to insert a new trade
- `/trades/<id>/edit` — edit an existing trade
- `/trades/<id>/delete` — delete a trade (confirmation prompt)
- `/analytics` — net direction breakdown per race with a bar chart

## Notes

- The database schema itself (Race/Trade/Outcome, keys, constraints)
  is untouched — this app just reads/writes through it via
  Flask-SQLAlchemy models that mirror the exact schema from Milestone 2.
- Per the course's AI Use Policy, this app layer (routes, templates,
  forms) is a legitimate use of AI assistance. The database design,
  schema, and original queries remain your own work.
- Before deploying, change `SECRET_KEY` via environment variable and
  turn off `debug=True` in `app.py`.
