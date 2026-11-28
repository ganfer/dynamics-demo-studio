"""Classify host-supplied preflight observations; offline, no network or authorization."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

# check: (owner, next action, reference)
CHECKS = {
    "host_tools": ("consultant", "Open Cowork with approved tools; if unavailable use offline output.", "troubleshooting.md#host"),
    "runtime": ("consultant", "Start a task with code execution available or use offline output.", "troubleshooting.md#host"),
    "dv_plugin": ("m365_admin", "Ask IT to install Microsoft Dataverse for your user/group.", "setup-dataverse.md"),
    "dv_auth": ("consultant", "Reconnect Microsoft Dataverse using your authorized work account.", "setup-dataverse.md"),
    "dv_target": ("consultant", "Disconnect Dataverse and reconnect to the requested sandbox URL.", "setup-dataverse.md"),
    "sandbox": ("environment_admin", "Verify the exact environment and Sandbox type via an approved metadata tool.", "administrator-guide.md"),
    "isolation": ("environment_admin", "Confirm isolation and review outbound automation before writes.", "administrator-guide.md"),
    "dv_metadata": ("dynamics_admin", "Check metadata access and environment availability; do not grant broad roles.", "permissions.md"),
    "dv_create": ("dynamics_admin", "Check the actual create tool and scoped permissions for the intended records.", "permissions.md"),
    "ci_plugin": ("m365_admin", "Enable Customer Insights in Cowork; ask IT if it is unavailable.", "setup-customer-insights.md"),
    "ci_auth": ("consultant", "Reconnect or sign in to Customer Insights with your authorized account.", "setup-customer-insights.md"),
    "ci_target": ("consultant", "Select the same verified sandbox in Customer Insights settings.", "setup-customer-insights.md"),
    "ci_mcp": ("power_platform_admin", "Check that Dataverse MCP is enabled for Customer Insights in this environment.", "setup-customer-insights.md"),
    "ci_license": ("licensing_admin", "Check Customer Insights entitlement and environment access.", "administrator-guide.md"),
    "ci_drafts": ("consultant", "Check whether the actual tools support draft-only creation; otherwise use files.", "troubleshooting.md"),
    "ci_bindings": ("dynamics_admin", "Review approved sender, brand and compliance references without changing them.", "permissions.md"),
}
GLOBAL = ("host_tools", "runtime", "dv_plugin", "dv_auth", "dv_target", "sandbox", "isolation", "dv_metadata")
REQUIRED = {
    "sales": GLOBAL + ("dv_create",),
    "marketing": GLOBAL + ("ci_plugin", "ci_auth", "ci_target", "ci_mcp", "ci_license", "ci_drafts", "ci_bindings"),
}
HOSTS = {"cowork", "github_copilot_vscode", "github_copilot_cli"}
STATUSES = {"pass", "fail", "unknown"}
REASONS = {"not_installed", "disabled", "expired", "wrong_target", "not_sandbox",
           "permission_denied", "license_missing", "policy_blocked", "unsupported",
           "not_verified", "unavailable", "transient", "not_confirmed"}

def origin(value):
    if not isinstance(value, str):
        raise ValueError("Environment URL required")
    try:
        u = urlsplit(value)
        if (u.scheme.lower() != "https" or not u.hostname or u.username or u.password
                or u.path not in ("", "/") or u.query or u.fragment or u.port not in (None, 443)):
            raise ValueError("Use the exact HTTPS environment origin")
        return "https://" + u.hostname.lower()
    except ValueError:
        raise ValueError("Use the exact HTTPS environment origin") from None

def assess(data):
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Unknown preflight schema")
    host = data.get("host", "cowork")
    if not isinstance(host, str) or host not in HOSTS:
        raise ValueError("Unsupported host; use offline preparation")
    scopes = data.get("scopes")
    if (not isinstance(scopes, list) or not scopes or
            any(not isinstance(s, str) or s not in REQUIRED for s in scopes)
            or len(set(scopes)) != len(scopes)):
        raise ValueError("Choose sales and/or marketing")
    target = origin(data.get("target_url"))
    obs = data.get("observations", {})
    if not isinstance(obs, dict) or set(obs) - set(CHECKS):
        raise ValueError("Unknown check")
    report = {}
    required = list(dict.fromkeys(c for s in scopes for c in REQUIRED[s]))
    for key in required:
        raw = obs.get(key, {})
        if not isinstance(raw, dict):
            raise ValueError("Observation must be an object")
        status = raw.get("status", "unknown")
        reason = raw.get("reason", "not_verified")
        if status == "pass" and "reason" in raw:
            status, reason = "unknown", "not_verified"
        if status not in STATUSES or reason not in REASONS:
            raise ValueError("Invalid observation")
        evidence = raw.get("evidence")
        if status != "unknown" and (not isinstance(evidence, str) or not evidence.strip()):
            status, reason = "unknown", "not_verified"
        if key in ("dv_target", "ci_target") and status == "pass":
            try:
                if origin(raw.get("observed_url")) != target:
                    status, reason = "fail", "wrong_target"
            except ValueError:
                status, reason = "unknown", "not_verified"
        if key == "sandbox" and status == "pass" and raw.get("environment_type") != "Sandbox":
            status = "fail" if raw.get("environment_type") else "unknown"
            reason = "not_sandbox" if status == "fail" else "not_verified"
        owner, action, reference = CHECKS[key]
        if host != "cowork":
            if key == "host_tools":
                action = "Open the supported GitHub Copilot agent session and verify actual MCP tools."
                reference = "setup-dataverse.md"
            elif key == "dv_plugin":
                owner, action = "power_platform_admin", "Verify Dataverse MCP and the allowed GitHub Copilot client; configure the official endpoint."
            elif key == "dv_auth":
                action = "Reconnect the official Dataverse MCP endpoint using the authorized work identity."
            elif key == "ci_plugin":
                status, reason = "fail", "unsupported"
        if host != "cowork" and key == "ci_plugin":
            owner, action = "consultant", "Native marketing is not supported by this pilot host; use Cowork or offline files."
        elif reason == "policy_blocked":
            owner, action = "it_security", "Ask IT to review the confirmed policy block; do not bypass it."
        elif reason == "unsupported":
            owner, action = "consultant", "This capability is unavailable; use the offline fallback."
        elif reason == "transient":
            owner, action = "consultant", "Retry the read-only check later; never retry an ambiguous write."
        elif key in ("dv_auth", "ci_auth") and reason == "permission_denied":
            owner, action = "dynamics_admin", "Ask the environment administrator to check scoped access."
        elif status == "unknown":
            action = "Obtain trusted evidence before proceeding. " + action
        report[key] = {"status": status, "reason": None if status == "pass" else reason,
                       "owner": owner, "action": None if status == "pass" else action,
                       "reference": reference}
    results = {}
    for scope in scopes:
        blockers = [k for k in REQUIRED[scope] if report[k]["status"] != "pass"]
        results[scope] = {"status": "blocked" if blockers else "checks_passed",
                          "blockers": blockers}
    for scope in scopes:
        results[scope]["native_write_contract_available"] = scope=="sales"
        if scope=="marketing":
            results[scope]["deployment_limitation"]="Schema 2 marketing writes disabled; separate experimental outreach email drafts and template draft pilot require native-emails.md / journeys-pilot.md checks"
            results[scope]["experimental_template_draft_pilot"]=host=="cowork"
            results[scope]["experimental_outreach_email_drafts"]=host=="cowork"
            results[scope]["automatic_publish_available"]=False
    return {"host": host, "target_url": target, "checks": report, "scopes": results,
            "offline_available": True, "write_authorized": False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--observations", required=True)
    p.add_argument("--out")
    a = p.parse_args()
    data = json.loads(Path(a.observations).read_text(encoding="utf-8"))
    result = json.dumps(assess(data), indent=2, ensure_ascii=False)
    if a.out:
        with Path(a.out).open("x", encoding="utf-8") as f:
            f.write(result + "\n")
    else:
        print(result)

if __name__ == "__main__":
    main()
