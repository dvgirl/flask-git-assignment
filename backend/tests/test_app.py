import unittest
from unittest.mock import MagicMock, patch

from pymongo.errors import PyMongoError

from backend.app import create_app


class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config.update(TESTING=True, MONGO_URI="mongodb://example.test")
        self.client = self.app.test_client()

    def test_api_returns_data_from_json_file(self):
        response = self.client.get("/api")

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.get_json(), list)
        self.assertEqual(response.get_json()[0]["title"], "Welcome")

    def test_form_submission_saves_and_redirects(self):
        mongo_client = MagicMock()
        database = MagicMock()
        collection = MagicMock()
        mongo_client.__enter__.return_value = mongo_client
        mongo_client.__getitem__.return_value = database
        database.__getitem__.return_value = collection

        with patch("backend.app.MongoClient", return_value=mongo_client):
            response = self.client.post(
                "/",
                data={"name": "Sam", "email": "sam@example.com", "message": "Hello"},
            )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], "/success")
        collection.insert_one.assert_called_once_with(
            {"name": "Sam", "email": "sam@example.com", "message": "Hello"}
        )

    def test_submission_error_stays_on_form_page(self):
        mongo_client = MagicMock()
        database = MagicMock()
        collection = MagicMock()
        mongo_client.__enter__.return_value = mongo_client
        mongo_client.__getitem__.return_value = database
        database.__getitem__.return_value = collection
        collection.insert_one.side_effect = PyMongoError("database unavailable")

        with patch("backend.app.MongoClient", return_value=mongo_client):
            response = self.client.post(
                "/",
                data={"name": "Sam", "email": "sam@example.com", "message": "Hello"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Location", response.headers)
        self.assertIn(b"Could not save your data right now", response.data)

    def test_api_submission_saves_and_returns_success(self):
        mongo_client = MagicMock()
        database = MagicMock()
        collection = MagicMock()
        mongo_client.__enter__.return_value = mongo_client
        mongo_client.__getitem__.return_value = database
        database.__getitem__.return_value = collection

        with patch("backend.app.MongoClient", return_value=mongo_client):
            response = self.client.post(
                "/api/submissions",
                json={"name": " Sam ", "email": "sam@example.com", "message": " Hello "},
            )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json(), {"message": "Submission saved successfully."})
        collection.insert_one.assert_called_once_with({
            "name": "Sam",
            "email": "sam@example.com",
            "message": "Hello",
        })

    def test_api_submission_rejects_missing_fields(self):
        response = self.client.post(
            "/api/submissions",
            json={"name": "Sam", "email": "sam@example.com", "message": " "},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()
