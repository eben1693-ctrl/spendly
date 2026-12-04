# Spendly — Setup Notes (Windows)

Commands used to set up and run this project on Windows (PowerShell).

> On Windows, `python3` opens the Microsoft Store instead of Python.
> Use `py` (before the venv exists) or `python` (after activating the venv).
> Mac/Linux commands like `source venv/bin/activate` don't work in PowerShell.

## 1. Create a virtual environment

```powershell
py -m venv venv
```

## 2. Activate it

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks the script, run this once, then try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 3. Install dependencies

```powershell
pip install -r requirements.txt
```

Installs Flask 3.1.3, Werkzeug 3.1.6, pytest 8.3.5, pytest-flask 1.3.0
(plus Jinja2, MarkupSafe, itsdangerous, click, blinker and pytest's helpers).

Check what's installed:

```powershell
pip list
```

## 4. Run the app

```powershell
python app.py
```

Then open http://127.0.0.1:5001 in a browser. Stop the server with `Ctrl+C`.

## 5. Git & GitHub (one-time setup)

Install Git (then close and reopen the terminal so `git` is found):

```powershell
winget install --id Git.Git -e --source winget
```

Create the repo and push it (already done for this project):

```powershell
git init -b main
git config user.name "eben1693-ctrl"
git config user.email "you@example.com"
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/eben1693-ctrl/spendly.git
git push -u origin main
```

The first push opens a browser to sign in to GitHub; after that it's remembered.

Repo: https://github.com/eben1693-ctrl/spendly

## 6. Saving future changes to GitHub

```powershell
git add .
git commit -m "describe your change"
git push
```

Useful checks:

```powershell
git status      # what changed
git log --oneline   # commit history
```
