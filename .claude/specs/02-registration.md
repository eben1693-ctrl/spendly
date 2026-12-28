# Spec: Registration

## 1. Overview

Make the `/register` page work. A visitor enters a name, email address and password; the app validates them, stores a new user with a hashed password, and sends the visitor to the login page. This is Step 2 of the Spendly roadmap. It is the first feature that writes user-supplied data to the database, and login (Step 3) needs real accounts to exist.

Sessions are not part of this step. Registering does not log the user in.

---

## 2. Depends on

- Step 1: Database setup. The `users` table and `get_db()` must exist and work.

---

## 3. Routes

- `GET /register` — show the registration form — public (already exists, unchanged)
- `POST /register` — validate the form, create the user, redirect to `/login` on success or re-render the form with an error — public

All other routes stay as they are.

---

## 4. Database changes

No database changes. The existing `users` table already has everything needed:

| Column | Notes for this step |
| --- | --- |
| name | Stored trimmed |
| email | Stored trimmed and lower-cased; the `UNIQUE` constraint enforces one account per address |
| password_hash | Output of `generate_password_hash`; the plain password is never stored |
| created_at | Filled by the column default |

Two helper functions are added to `database/db.py` (no schema change): see section 7.

---

## 5. Templates

**Create:** none

**Modify:**

- `templates/register.html`
  - Keep the existing layout and the `{% if error %}` block.
  - Re-fill the name and email inputs from the submitted values after a failed attempt. Never re-fill the password.
  - Let Jinja auto-escape the re-filled values (no `|safe`).

---

## 6. Behaviour of `POST /register`

Read `name`, `email` and `password` from `request.form`.

| Check | Error message shown |
| --- | --- |
| Name empty after trimming | "Please enter your name." |
| Email empty or not shaped like `something@something.something` | "Please enter a valid email address." |
| Password shorter than 8 characters | "Password must be at least 8 characters." |
| Email already registered | "An account with this email already exists." |

- Run the checks in the order above and show the first failure.
- On any failure, re-render `register.html` with the error and the submitted name and email, with HTTP status 400.
- Do the duplicate check by catching `sqlite3.IntegrityError` from the insert (not only by a prior `SELECT`), so two simultaneous sign-ups cannot create two accounts.
- On success, redirect to `/login` with HTTP status 302.
- The error message for a duplicate email may reveal that the address is registered. That is accepted for this step.

---

## 7. Files to change

- `app.py`
  - Import `request`, `redirect`, `url_for`, and `sqlite3`.
  - Allow `POST` on `register()` and implement section 6.
- `database/db.py`
  - Add `create_user(name, email, password)` which hashes the password with `generate_password_hash`, inserts the row with a parameterised query, and returns the new user id. It lets `sqlite3.IntegrityError` propagate.
  - Add `get_user_by_email(email)` which returns the matching row or `None`, using a parameterised query. (Used by tests now and by login in Step 3.)
- `templates/register.html` — see section 5.

---

## 8. Files to create

- `tests/test_registration.py` — pytest tests for the behaviour in section 6, run against a temporary database file (not `spendly.db`).

---

## 9. New dependencies

No new dependencies. `pytest` and `pytest-flask` are already in `requirements.txt`.

---

## 10. Rules for implementation

- No SQLAlchemy or ORMs.
- Parameterised queries only. No string formatting or concatenation in SQL.
- Passwords hashed with werkzeug (`generate_password_hash`). Never log or store the plain password.
- Use CSS variables. Never hardcode hex values. Reuse the existing `.auth-error` style; add no new colours.
- All templates extend `base.html`.
- Link between pages with `url_for('<function name>')`. Do not rename route functions.
- Do not add sessions, cookies or a `secret_key` in this step. Login and sessions belong to Step 3.
- Do not change the schema or `seed_db()`.
- Keep the demo user (`demo@spendly.com`) working.

---

## 11. Definition of done

- [ ] `python app.py` starts without errors and `GET /register` shows the form.
- [ ] Submitting a new name, a new email and an 8+ character password redirects to `/login`.
- [ ] After that, a new row exists in `users` with the trimmed name and a lower-cased email.
- [ ] The stored `password_hash` is a werkzeug hash (starts with `scrypt:` or `pbkdf2:`), not the plain password, and `check_password_hash` accepts the original password.
- [ ] Registering `Demo@Spendly.com` (different case) shows "An account with this email already exists." and creates no second row.
- [ ] Submitting a 7-character password shows the password error and creates no row.
- [ ] Submitting a blank name (spaces only) shows the name error and creates no row.
- [ ] Submitting `abc` as the email shows the email error and creates no row.
- [ ] After a failed attempt the name and email fields keep what was typed, and the password field is empty.
- [ ] Entering `<script>alert(1)</script>` as the name and failing validation shows it as plain text, not executed.
- [ ] The "Sign in" link on the page still goes to `/login`.
- [ ] `pytest` passes, and the tests do not touch `spendly.db`.
