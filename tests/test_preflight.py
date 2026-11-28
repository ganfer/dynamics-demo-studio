import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github/skills/dynamics-demo/scripts"))
from preflight import assess, CHECKS

class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.data = {"schema_version": 1, "target_url": "https://demo.crm4.dynamics.com",
                     "scopes": ["sales", "marketing"], "observations": {
                         k: {"status": "pass", "evidence": "Mock host observation"} for k in CHECKS}}
        for key in ("dv_target", "ci_target"):
            self.data["observations"][key]["observed_url"] = self.data["target_url"]
        self.data["observations"]["sandbox"]["environment_type"] = "Sandbox"
    def test_ready_never_authorizes(self):
        r = assess(self.data)
        self.assertTrue(all(x["status"] == "checks_passed" for x in r["scopes"].values()))
        self.assertFalse(r["write_authorized"])
    def test_missing_observation_unknown(self):
        del self.data["observations"]["dv_plugin"]
        r = assess(self.data)
        self.assertEqual(r["checks"]["dv_plugin"]["status"], "unknown")
        self.assertEqual(r["scopes"]["sales"]["status"], "blocked")
    def test_missing_evidence_unknown(self):
        del self.data["observations"]["dv_auth"]["evidence"]
        self.assertEqual(assess(self.data)["checks"]["dv_auth"]["status"], "unknown")
    def test_ci_failure_does_not_block_sales(self):
        self.data["observations"]["ci_plugin"] = {"status": "fail", "reason": "not_installed", "evidence": "Mock admin inventory"}
        r = assess(self.data)
        self.assertEqual(r["scopes"]["sales"]["status"], "checks_passed")
        self.assertEqual(r["scopes"]["marketing"]["status"], "blocked")
        self.assertEqual(r["checks"]["ci_plugin"]["owner"], "m365_admin")
    def test_github_copilot_sales_pilot_does_not_enable_marketing(self):
        for host in ("github_copilot_vscode", "github_copilot_cli"):
            data = dict(self.data, host=host)
            result = assess(data)
            self.assertEqual(result["host"], host)
            self.assertEqual(result["scopes"]["sales"]["status"], "checks_passed")
            self.assertEqual(result["scopes"]["marketing"]["status"], "blocked")
            self.assertFalse(result["scopes"]["marketing"]["experimental_outreach_email_drafts"])
            self.assertFalse(result["scopes"]["marketing"]["experimental_template_draft_pilot"])
            self.assertFalse(result["write_authorized"])
            blocked = copy.deepcopy(data)
            del blocked["observations"]["dv_plugin"]
            result = assess(blocked)
            self.assertEqual(result["scopes"]["sales"]["status"], "blocked")
            self.assertEqual(result["checks"]["dv_plugin"]["owner"], "power_platform_admin")
            self.assertIn("MCP", result["checks"]["dv_plugin"]["action"])

    def test_unknown_host_fails_closed(self):
        for host in ("github_cloud_agent", "github_copilot_app", "unknown", None):
            with self.assertRaises(ValueError): assess(dict(self.data, host=host))

    def test_sales_does_not_require_ci(self):
        self.data["scopes"] = ["sales"]
        self.assertNotIn("ci_mcp", assess(self.data)["checks"])
    def test_wrong_target(self):
        self.data["observations"]["dv_target"]["observed_url"] = "https://other.crm4.dynamics.com"
        r = assess(self.data)
        self.assertEqual(r["checks"]["dv_target"]["reason"], "wrong_target")
        self.assertTrue(all(x["status"] == "blocked" for x in r["scopes"].values()))
    def test_ci_target_independent(self):
        self.data["observations"]["ci_target"]["observed_url"] = "https://other.crm4.dynamics.com"
        r = assess(self.data)
        self.assertEqual(r["scopes"]["sales"]["status"], "checks_passed")
        self.assertEqual(r["scopes"]["marketing"]["status"], "blocked")
    def test_non_sandbox(self):
        for t in ("Production", "Default", "Developer", "Trial", ""):
            d = copy.deepcopy(self.data)
            d["observations"]["sandbox"]["environment_type"] = t
            self.assertEqual(assess(d)["scopes"]["sales"]["status"], "blocked")
    def test_policy_escalation(self):
        self.data["observations"]["dv_auth"] = {"status":"fail","reason":"policy_blocked","evidence":"Mock confirmed policy"}
        self.assertEqual(assess(self.data)["checks"]["dv_auth"]["owner"], "it_security")
    def test_permission_escalation(self):
        self.data["observations"]["dv_auth"] = {"status":"fail","reason":"permission_denied","evidence":"Mock confirmed privilege"}
        self.assertEqual(assess(self.data)["checks"]["dv_auth"]["owner"], "dynamics_admin")
    def test_unsupported_fallback(self):
        self.data["observations"]["ci_drafts"] = {"status":"fail","reason":"unsupported","evidence":"Mock tool schema"}
        r = assess(self.data)
        self.assertTrue(r["offline_available"])
        self.assertEqual(r["scopes"]["marketing"]["status"], "blocked")
    def test_invalid_url(self):
        for url in ("http://demo.example", "https://user:pass@demo.example", "https://demo.example/path", "https://demo.example?x=y"):
            d = dict(self.data, target_url=url)
            with self.assertRaises(ValueError):
                assess(d)
    def test_unknown_schema(self):
        with self.assertRaises(ValueError):
            assess(dict(self.data, schema_version=2))
    def test_recheck_after_fix(self):
        self.data["observations"]["ci_target"]["observed_url"] = "https://other.crm4.dynamics.com"
        self.assertEqual(assess(self.data)["scopes"]["marketing"]["status"], "blocked")
        self.data["observations"]["ci_target"]["observed_url"] = self.data["target_url"]
        self.assertEqual(assess(self.data)["scopes"]["marketing"]["status"], "checks_passed")
        scope = assess(self.data)["scopes"]["marketing"]
        self.assertFalse(scope["native_write_contract_available"])
        self.assertTrue(scope["experimental_template_draft_pilot"])
        self.assertTrue(scope["experimental_outreach_email_drafts"])
        self.assertFalse(scope["automatic_publish_available"])
