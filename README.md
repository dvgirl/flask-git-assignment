# Flask Git Assignment

This Flask project serves a page at `/` and JSON data from `data.json` at
`/api`. The home page also includes a form that saves submissions to MongoDB
Atlas.

## Run locally

1. Create and activate a virtual environment.
2. Install the packages with `pip install -r requirements.txt`.
3. Set `MONGO_URI` to your MongoDB Atlas connection string. The database and
   collection default to `assignment_app` and `submissions`; optionally set
   `MONGO_DATABASE` and `MONGO_COLLECTION` to change them.
4. Start the app with `python app.py` and open `http://127.0.0.1:5000/`.
5. View the JSON response at `http://127.0.0.1:5000/api`.

The Atlas connection string is read from the environment, not stored in the
source code. In Atlas, allow network access from your machine and use a
database user with permission to insert documents into the selected database.
