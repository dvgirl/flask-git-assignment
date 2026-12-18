import json
import os

from flask import Flask, jsonify, redirect, render_template, request, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def create_app():
    app = Flask(__name__)
    app.config["MONGO_URI"] = os.environ.get("MONGO_URI")
    app.config["MONGO_DATABASE"] = os.environ.get("MONGO_DATABASE", "assignment_app")
    app.config["MONGO_COLLECTION"] = os.environ.get("MONGO_COLLECTION", "submissions")

    @app.get("/api")
    def api():
        try:
            file_path = os.path.join(app.root_path, "data.json")
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError:
            app.logger.error("data.json contains invalid JSON")
            return jsonify({"error": "Could not load API data."}), 500
        except OSError:
            app.logger.error("Could not open data.json")
            return jsonify({"error": "Could not load API data."}), 500

        if not isinstance(data, list):
            app.logger.error("data.json must contain a JSON list")
            return jsonify({"error": "Could not load API data."}), 500

        return jsonify(data)

    @app.post("/api/submissions")
    def create_submission():
        submission = request.get_json(silent=True)
        fields = ("name", "email", "message")
        if not isinstance(submission, dict) or any(
            not isinstance(submission.get(field), str)
            or not submission[field].strip()
            for field in fields
        ):
            return jsonify({"error": "Please fill in all fields."}), 400

        if not app.config["MONGO_URI"]:
            return jsonify({"error": "MongoDB is not configured. Please set MONGO_URI."}), 503

        document = {field: submission[field].strip() for field in fields}
        try:
            with MongoClient(app.config["MONGO_URI"]) as mongo:
                collection = mongo[app.config["MONGO_DATABASE"]][
                    app.config["MONGO_COLLECTION"]
                ]
                collection.insert_one(document)
        except PyMongoError:
            app.logger.exception("Could not save form submission")
            return jsonify({
                "error": "Could not save your data right now. Please try again."
            }), 500

        return jsonify({"message": "Submission saved successfully."}), 201

    @app.route("/", methods=["GET", "POST"])
    def index():
        error = None
        name = ""
        email = ""
        message = ""

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            message = request.form.get("message", "").strip()

            if name == "" or email == "" or message == "":
                error = "Please fill in all fields."
            elif not app.config["MONGO_URI"]:
                error = "MongoDB is not configured. Please set MONGO_URI."
            else:
                try:
                    with MongoClient(app.config["MONGO_URI"]) as mongo:
                        database = mongo[app.config["MONGO_DATABASE"]]
                        collection = database[app.config["MONGO_COLLECTION"]]
                        collection.insert_one({
                            "name": name,
                            "email": email,
                            "message": message,
                        })
                except PyMongoError:
                    app.logger.exception("Could not save form submission")
                    error = "Could not save your data right now. Please try again."
                else:
                    return redirect(url_for("success"))

        return render_template(
            "index.html",
            error=error,
            name=name,
            email=email,
            message=message,
        )

    @app.get("/success")
    def success():
        return render_template("success.html")

    return app


app = create_app()


if __name__ == "__main__":
    app.run()
