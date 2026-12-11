# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Spendly — a Flask expense tracker built as a step-by-step teaching project. Windows is the primary dev platform (see `SETUP.md`): use `py` before the venv exists and `python` after; `python3` opens the Microsoft Store.

## Commands

```powershell
.\venv\Scripts\Activate.ps1      # activate venv (py -m venv venv to create)
pip install -r requirements.txt  # Flask, Werkzeug, pytest, pytest-flask
python app.py                    # dev server at http://127.0.0.1:5001 (debug on)
pytest                           # run tests (none exist yet)
pytest path/to/test_file.py::test_name   # single test
```

No linter or build step is configured.

## Architecture

- `app.py` — single Flask app with all routes. Implemented routes only render templates (`/`, `/register`, `/login`, `/terms`, `/privacy`). `/register` and `/login` are GET-only for now — no form handling or sessions yet.
- Placeholder routes (`/logout`, `/profile`, `/expenses/add`, `/expenses/<id>/edit`, `/expenses/<id>/delete`) return stub strings labelled "coming in Step N"; they are meant to be implemented in that order.
- `database/db.py` — `get_db()` (SQLite connection to `spendly.db` in the project root, `row_factory = sqlite3.Row`, foreign keys on), `init_db()` (`users` and `expenses` tables via `CREATE TABLE IF NOT EXISTS`), `seed_db()` (demo user `demo@spendly.com` / `demo123` plus 8 expenses, skipped if any user exists), and the fixed `CATEGORIES` list. `app.py` calls `init_db()` and `seed_db()` at import time.
- `templates/` — Jinja templates extending `base.html`; `static/css/style.css` and `static/js/main.js` hold the styling and scripts (landing page has a hero dashboard preview and a "See how it works" video modal).
- `.gitignore` excludes `venv/`, `spendly.db` (the SQLite file name), and `.claude/plans/`.
- Templates link with `url_for('<function name>')` (e.g. `url_for('login')`), so renaming a route function in `app.py` breaks every template that links to it. `base.html` holds the nav and footer links.
- `static/js/main.js` is essentially empty (one line); the video modal logic is not there, so check `landing.html` before assuming where it lives.
