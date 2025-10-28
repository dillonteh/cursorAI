# HS Sports Booking (Python/Flask)

## Quick start
1. Create and activate a virtualenv
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. Install dependencies
   ```bash
   pip install -r pyapp/requirements.txt
   ```
3. Run the app
   ```bash
   python pyapp/app.py
   ```
4. Open the UI at `http://localhost:5000`

The app stores data in `data/app.db` (shared with the Node version). Static files are served from `public/`.

## VS Code
- Select the Python interpreter: Command Palette → Python: Select Interpreter → choose `.venv`
- Debug: use the preconfigured `Flask (pyapp)` launch in `.vscode/launch.json`
