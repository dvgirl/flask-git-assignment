# Flask and Express Assignment

This project keeps the Assignment 2 Flask behavior and adds an Express
frontend. The frontend serves a form for `name`, `email`, and `message`, then
forwards submissions to Flask. Flask stores them in MongoDB and continues to
serve the existing JSON data at `/api`.

## Project layout

- `frontend/` - Express server and browser form.
- `backend/` - Flask application, templates, JSON data, and tests.
- `docker-compose.yaml` - Runs both services on one Docker network.

## Run with Docker Compose

1. Copy `.env.example` to `.env` and set `MONGO_URI` to your MongoDB Atlas
   connection string. The database and collection default to `assignment_app`
   and `submissions`.
2. Run `docker compose up --build`.
3. Open `http://localhost:3000`. Flask is also reachable at
   `http://localhost:5000`; its JSON data endpoint is `/api`.

The form is served by Express and the Express server forwards submissions over
the Compose network to Flask at `http://backend:5000/api/submissions`.
MongoDB Atlas credentials are read from `.env`; do not commit that file.
Both service images use dedicated Dockerfiles, exclude local dependencies and
secrets from their build contexts, and run as non-root users.

## Run locally

Start Flask from the `backend/` directory after installing
`backend/requirements.txt` and setting `MONGO_URI`:

```powershell
cd backend
python app.py
```

In another terminal, start Express:

```powershell
cd frontend
npm install
$env:BACKEND_URL = "http://localhost:5000"
npm start
```

Open `http://localhost:3000`.

## Tests

From the project root, run:

```powershell
python -m unittest discover -s backend/tests
```

## Build and publish Docker Hub images

Set `DOCKERHUB_USERNAME` in `.env`, sign in with `docker login`, then run:

```powershell
docker compose build
docker compose push
```

This publishes `assignment-frontend:latest` and `assignment-backend:latest`
under the configured Docker Hub account.
