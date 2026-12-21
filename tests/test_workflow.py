import os
import tempfile
import unittest
from fastapi.testclient import TestClient
from app import app, CONFIG

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["DEMO_DB"] = self.tmp.name+"/test.sqlite3"
        self.client = TestClient(app)

    def tearDown(self):
        os.environ.pop("DEMO_DB", None)
        self.tmp.cleanup()

    def run_demo(self, **overrides):
        res = self.client.post("/api/runs", json=dict(CONFIG["sample"], **overrides))
        self.assertEqual(res.status_code, 201, res.text)
        return res.json()

    def test_health_and_ui(self):
        self.assertEqual(self.client.get("/health").json()["status"], "ok")
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/api/config").status_code, 200)

    def test_happy_path_and_history(self):
        r = self.run_demo()
        self.assertEqual(r["status"], 'Cart ready')
        self.assertIn('Confirm simulated order', r["actions"])
        response = self.client.post("/api/runs/"+r["id"]+"/action", json={"action":'Confirm simulated order'})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["status"], 'Order recorded (simulated)')
        self.assertEqual(self.client.get("/api/runs").json()[0]["status"], 'Order recorded (simulated)')
        self.assertEqual(self.client.post("/api/runs/"+r["id"]+"/action", json={"action":'Confirm simulated order'}).status_code, 409)

    def test_negative_case(self):
        r = self.run_demo(**{'product': 'Desk planter'})
        self.assertEqual(r["status"], 'Out of stock / insufficient stock')
        self.assertEqual(r["actions"], [])
    def test_missing_fields_and_unknown_action(self):
        self.assertEqual(self.client.post("/api/runs", json={}).status_code, 422)
        r = self.run_demo()
        self.assertEqual(self.client.post("/api/runs/"+r["id"]+"/action", json={"action":"not allowed"}).status_code, 409)
        self.assertEqual(self.client.get("/api/runs/not-found/download").status_code, 404)

    def test_information_does_not_order(self):
        r = self.run_demo(message="Show products catalog browse")
        self.assertEqual(r["actions"], [])
    def test_cart_price(self):
        self.assertEqual(self.run_demo()["total"], 48)
