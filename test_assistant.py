import unittest
from unittest.mock import patch
from xml.etree.ElementTree import fromstring
from fastapi.testclient import TestClient
from voice_core import respond
from voice_api import app

class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.patcher = patch("voice_api.record_event")
        self.record = self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_catalog(self):
        for question, expected in {
            "find housing": "housing",
            "food assistance": "food",
            "accessible bus": "transportation",
            "fitness classes": "wellness",
            "Medicare coverage": "insurance",
            "job training": "employment",
            "caregiver respite": "caregiving",
            "elder abuse": "protection",
            "legal aid": "legal",
        }.items():
            with self.subTest(question=question):
                reply = respond(question)
                self.assertEqual(reply.intent, expected)
                self.assertEqual(reply.source_id, expected)

    def test_safety_and_flow(self):
        self.assertEqual(respond("unknown").intent, "fallback")
        self.assertEqual(respond("").intent, "timeout")
        self.assertTrue(respond("representative").close)
        self.assertTrue(respond("goodbye").close)
        self.assertEqual(respond("eligible for meals?").intent, "eligibility")
        self.assertEqual(respond("my SSN is 000000000").intent, "privacy")

    def test_health_and_text(self):
        self.assertEqual(self.client.get("/health").json()["status"], "ok")
        response = self.client.post("/ask", json={"text": "transportation"})
        self.assertEqual(response.json()["source_id"], "transportation")
        self.record.assert_called_with("transportation")

    def test_voice_gather(self):
        root = fromstring(self.client.post("/voice").text)
        gather = root.find("Gather")
        self.assertEqual(gather.attrib["timeout"], "8")
        self.assertEqual(gather.attrib["action"], "/ask_question")
        self.assertEqual(gather.attrib["actionOnEmptyResult"], "true")

    def test_voice_followup(self):
        response = self.client.post("/ask_question", data={"SpeechResult": "food", "From": "not retained"})
        root = fromstring(response.text)
        self.assertIn("meal delivery", root.find("Gather/Say").text)
        self.record.assert_called_with("food")
        self.assertNotIn("not retained", response.text)

    def test_timeout_and_end(self):
        root = fromstring(self.client.post("/ask_question", data={"SpeechResult": ""}).text)
        self.assertIn("did not hear", root.find("Gather/Say").text)
        root = fromstring(self.client.post("/ask_question", data={"SpeechResult": "operator"}).text)
        self.assertIsNotNone(root.find("Hangup"))
        self.assertEqual(self.client.post("/ask_question", json={"SpeechResult": "food"}).status_code, 415)
        self.assertEqual(self.client.post("/ask", json={"text": "x"*1001}).status_code, 422)

if __name__ == "__main__":
    unittest.main()
