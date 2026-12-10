# Attrition Cost Dashboard

Streamlit app with sign-in, access requests, an admin page and saved pilot data.

## Run locally
    pip install -r requirements.txt
    set ADMIN_EMAIL=you@example.com
    set ADMIN_PASSWORD=choose-a-strong-password
    python -m streamlit run app.py

Without DATABASE_URL the app uses a local SQLite file (local.db).
The admin account is created on first start from ADMIN_EMAIL and ADMIN_PASSWORD.

## Deploy (Render free web service + Neon free Postgres)
1. Create a free Postgres database on neon.com and copy its connection string.
2. On render.com: New > Blueprint, pick this repository (render.yaml is included).
3. Set the environment variables DATABASE_URL, ADMIN_EMAIL and ADMIN_PASSWORD.
4. Open the onrender.com link, sign in as admin, and approve people from the Admin page.

The free Render service sleeps after 15 minutes without visitors and takes about a minute to wake up.

## Other commands
    pip install -r requirements-ml.txt && python ml.py   # retrain and re-evaluate the models
    python -m pytest -q tests                            # check the engine against the report figures
