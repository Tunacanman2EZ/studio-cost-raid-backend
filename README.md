# Studio Cost Raid Backend

Basic backend project setup for Studio Cost Raid. We will measure a cloud server.

A Flask API with JWT login and Teams that belong to the user who made them. It runs two ways: on your own computer with Python, or in Docker with a Postgres database.

---

## Environment variables

Both ways of running need a `.env` file in the project folder. It holds secrets, so it is never committed (it is in `.gitignore`). Do this after you clone, inside the project folder (each way to run below says when).

1. Copy the template:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Open `.env` and set:

   | Variable | What it is | Example |
   | --- | --- | --- |
   | `FLASK_ENV` | Which settings to use | `development` |
   | `DATABASE_URL` | The database for local runs | `sqlite:///dev.db` (saved as `instance/dev.db`) |
   | `JWT_SECRET_KEY` | The key that signs login tokens | a long random string |

3. Make a random `JWT_SECRET_KEY` with:

   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Paste the result into `.env`. Do **not** commit the real value.

---

## Run on your computer (Python)

1. Clone the repository and go into the folder:

   ```powershell
   git clone https://github.com/Tunacanman2EZ/studio-cost-raid-backend.git
   cd studio-cost-raid-backend
   ```

2. Create and turn on a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   Check it is the venv's Python (the path should end in `venv\Scripts\python.exe`):

   ```powershell
   python -c "import sys; print(sys.executable)"
   ```

3. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Create your `.env` (see [Environment variables](#environment-variables)).

5. Create the database tables:

   ```powershell
   flask --app studio_cost_raid:create_app db upgrade
   ```

6. Start the app:

   ```powershell
   python run.py
   ```

7. Check it works: open the address it prints, plus `/health`. You should get `{"status": "ok"}`.

---

## Run with Docker Compose

This starts two containers: `web` (the Flask app with Gunicorn) and `db` (Postgres 16).

### 1. Prerequisites

- Docker Desktop installed and running (Windows 10/11, macOS, or Linux)
- Git installed

### 2. Clone the project

```powershell
git clone https://github.com/Tunacanman2EZ/studio-cost-raid-backend.git
cd studio-cost-raid-backend
```

### 3. Create your `.env`

Docker reads it too (`env_file: .env` in `docker-compose.yml`), and stops with "env file not found" without it. Follow [Environment variables](#environment-variables).

Inside Docker, `DATABASE_URL` from `docker-compose.yml` replaces the one in `.env`, so the app uses Postgres, not sqlite.

### 4. Build and start

```powershell
docker compose up --build
```

Leave this window open. The app is ready when it prints `Listening at: http://0.0.0.0:8000`.

### 5. Create the database tables

In a **second** PowerShell window, in the same folder:

```powershell
docker compose exec web flask --app studio_cost_raid:create_app db upgrade
```

A new database is empty, so do this on the first run.

### 6. Check it works

```powershell
curl.exe -i http://localhost:8000/health
```

You should see `HTTP/1.1 200 OK` and `{"status": "ok"}`. In PowerShell, type `curl.exe`, not `curl`.

### 7. Stop and restart

```powershell
docker compose down
docker compose up
```

The database is kept in the `raid_db_data` volume, so your users and teams are still there after a restart. `docker compose down -v` deletes the volume and all the data.

---

## Changing the models (migrations)

Run these from the project folder, with the virtual environment on. The `migrations/` folder is already in the repo, so `flask db init` is never needed.

1. After changing a model, create a migration:

   ```powershell
   flask --app studio_cost_raid:create_app db migrate -m "describe your change"
   ```

2. Apply it to your database:

   ```powershell
   flask --app studio_cost_raid:create_app db upgrade
   ```

3. Commit the new file in `migrations/versions/` with your model change.
