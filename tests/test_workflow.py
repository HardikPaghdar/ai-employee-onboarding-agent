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
        self.assertEqual(r["status"], 'Checklist ready')
        self.assertIn('Approve onboarding plan', r["actions"])
        response = self.client.post("/api/runs/"+r["id"]+"/action", json={"action":'Approve onboarding plan'})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["status"], 'Plan approved (demo)')
        self.assertEqual(self.client.get("/api/runs").json()[0]["status"], 'Plan approved (demo)')
        self.assertEqual(self.client.post("/api/runs/"+r["id"]+"/action", json={"action":'Approve onboarding plan'}).status_code, 409)

    def test_negative_case(self):
        r = self.run_demo(**{'packet': 'Awaiting HR review'})
        self.assertEqual(r["status"], 'HR review required')
        self.assertEqual(r["actions"], [])
    def test_missing_fields_and_unknown_action(self):
        self.assertEqual(self.client.post("/api/runs", json={}).status_code, 422)
        r = self.run_demo()
        self.assertEqual(self.client.post("/api/runs/"+r["id"]+"/action", json={"action":"not allowed"}).status_code, 409)
        self.assertEqual(self.client.get("/api/runs/not-found/download").status_code, 404)

    def test_role_and_work_mode_change_tasks(self):
        r = self.run_demo(role="Sales", mode="Office")
        titles = [t["title"] for t in r["tasks"]]
        self.assertIn("Review CRM training checklist", titles)
        self.assertNotIn("Review remote working setup checklist", titles)
    def test_unknown_request_goes_to_manual_review(self):
        r = self.run_demo(notes="xyz qqq")
        self.assertIn("Review additional request manually", [t["title"] for t in r["tasks"]])
    def test_approval_records_local_task_state(self):
        r = self.run_demo()
        response = self.client.post("/api/runs/"+r["id"]+"/action", json={"action":"Approve onboarding plan"}).json()
        self.assertTrue(all(t["state"] == "Assigned (demo)" for t in response["tasks"]))
    def test_reject_non_demo_alias(self):
        res = self.client.post("/api/runs", json=dict(CONFIG["sample"], alias="Not a demo alias"))
        self.assertEqual(res.status_code, 422)

    def test_export_contains_persisted_state(self):
        r = self.run_demo()
        expected = self.client.get("/api/runs").json()[0]
        export = self.client.get("/api/runs/"+r["id"]+"/download")
        self.assertEqual(export.status_code, 200)
        self.assertIn("attachment", export.headers["content-disposition"])
        self.assertEqual(export.json(), expected)

    def test_invalid_action_payload_and_unknown_run(self):
        self.assertEqual(self.client.post("/api/runs/missing/action", json={"action":"anything"}).status_code, 404)
        r = self.run_demo()
        self.assertEqual(self.client.post("/api/runs/"+r["id"]+"/action", json={"action":"x","extra":"y"}).status_code, 422)
