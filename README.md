# Airbnb Data Analysis Dashboard

Interactive Dash & Plotly dashboard for analyzing Airbnb listings data.

## Opening in PyCharm

1. Open **PyCharm** (`File -> Open...`) and select this `Airbnb_Dashboard` folder on your Desktop.
2. PyCharm will detect the pre-configured `.venv` virtual environment and the **Airbnb Dashboard** run configuration.
3. Click the **Run** button (or run `python app.py` in the PyCharm terminal).
4. Open the local URL shown in the console (typically `http://127.0.0.1:8050/`) in your browser.

## Deploying on Render

This repository includes [render.yaml](render.yaml) and exposes `server = app.server` in `app.py`:

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:server`
