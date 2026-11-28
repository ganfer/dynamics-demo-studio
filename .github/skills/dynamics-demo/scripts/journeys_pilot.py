"""Seal experimental native Journey draft and manual activation review plans.

Offline helper only: cannot authenticate host evidence, invoke a tool, publish or send.
"""
import argparse
import hashlib
import json
import re
import uuid
from datetime import datetime, timezone, timedelta
from pathlib import Path
from demo_session import verify as verify_bundle
from native_plan import validate_target, require, nonempty

API = "msdynmkt_CreateJourneyFromTemplate"
DRAFT_CHECKS = {"isolated", "same_connector_target", "official_tool_schema",
                "template_is_dedicated_demo", "template_matches_blueprint",
                "all_references_demo_only", "no_automatic_side_effects",
                "name_unused", "scoped_permissions"}
LIVE_CHECKS = {"isolated", "same_connector_target", "outbound_delivery_blocked",
               "no_external_actions", "draft_readback", "same_batch_native_draft", "actual_journey_matches_blueprint", "content_validated",
               "sender_compliance_reviewed", "static_empty_segment",
               "segment_cannot_gain_members", "no_reentry_or_triggers",
               "schedule_reviewed", "stop_procedure_reviewed"}


def guid(value):
    require(isinstance(value, str), "GUID required")
    return str(uuid.UUID(value))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def timestamp(value):
    require(isinstance(value, str), "Timestamp required")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(dt.tzinfo is not None, "Explicit time zone required")
    return dt.astimezone(timezone.utc)


def checks(evidence, required, now):
    require(isinstance(evidence, dict) and set(evidence) == required, "Exact reviewed checks required")
    for item in evidence.values():
        require(isinstance(item, dict) and set(item) == {"status", "source", "observed_at"}
                and item["status"] == "pass" and nonempty(item["source"]),
                "All observations must be verified; unknown blocks")
        observed = timestamp(item["observed_at"])
        require(now - timedelta(minutes=15) <= observed <= now,
                "Observation stale or in future; recheck")


def source(bundle, journey_id):
    root = Path(bundle)
    session = verify_bundle(root)
    batch = guid(session["batch_id"])
    manifest = json.loads((root/"bundle-manifest.json").read_text(encoding="utf-8"))
    require(manifest.get("synthetic") is True, "Synthetic bundle required")
    campaign = json.loads((root/"campaign/journeys.json").read_text(encoding="utf-8"))
    require(campaign.get("status") == "draft_only" and campaign.get("nativeImport") is False,
            "Offline journey blueprint required")
    items = [j for j in campaign["items"] if j.get("id") == journey_id]
    require(len(items) == 1, "Select exactly one source journey")
    return batch, hashlib.sha256((root/"bundle-integrity.json").read_bytes()).hexdigest(), items[0]


def draft(bundle, request, now=None):
    now = now or datetime.now(timezone.utc)
    require(isinstance(request, dict) and set(request) ==
            {"target", "journey_id", "template_id", "tool", "binding", "evidence"},
            "Unexpected draft request fields")
    target = validate_target(request["target"])
    checks(request["evidence"], DRAFT_CHECKS, now)
    batch, inventory, blueprint = source(bundle, request["journey_id"])
    require(nonempty(request["tool"]) and request["tool"].split("/")[-1].split(".")[-1] == "invoke_api",
            "Official discovered invoke_api tool required")
    binding = request["binding"]
    require(isinstance(binding, dict) and set(binding) == {"api_key", "parameters_key"},
            "Discover exact API and parameter argument keys")
    ak, pk = binding["api_key"], binding["parameters_key"]
    require(nonempty(ak) and nonempty(pk) and ak != pk, "Invalid argument binding")
    template_id = guid(request["template_id"])
    title = blueprint["title"]
    require(nonempty(title), "Source journey title required")
    name = "[DEMO " + uuid.UUID(batch).hex[:12] + "] " + title[:100]
    args = {ak: API, pk: {"msdynmkt_journeytemplateid": template_id,
                        "msdynmkt_journeyname": name,
                        "msdynmkt_createmode": "Draft"}}
    return {"schema_version": 1, "mode": "experimental_template_draft",
            "target": target, "batch_id": batch, "bundle_sha256": inventory,
            "journey_id": blueprint["id"], "blueprint_sha256": digest(blueprint),
            "request": request, "arguments": args, "tool": request["tool"],
            "effect": "create_draft_only", "live_operations": False}


def verify_draft(sealed, bundle, current_request, approved_digest, now=None):
    plan = draft(bundle, current_request, now)
    require(sealed == seal(plan) and sealed["sha256"] == approved_digest,
            "Draft plan, target, source or approval changed")
    return plan


def activation(bundle, request, now=None):
    """Review only: one manually published empty-audience, no-delivery demo journey."""
    now = now or datetime.now(timezone.utc)
    require(isinstance(request, dict) and set(request) ==
            {"target", "journey_id", "native_journey_id", "etag", "segment_id",
             "audience_count", "eligible_count", "native_status", "start_at",
             "end_at", "evidence"}, "Unexpected activation request fields")
    target = validate_target(request["target"])
    checks(request["evidence"], LIVE_CHECKS, now)
    batch, inventory, blueprint = source(bundle, request["journey_id"])
    require(blueprint["entry"]["type"] == "segment", "Trigger journeys excluded from live pilot")
    require(request["native_status"] == "Draft", "Only a reviewed new draft")
    require(nonempty(request["etag"]), "Native draft ETag required")
    require(type(request["audience_count"]) is int and request["audience_count"] == 0
            and type(request["eligible_count"]) is int and request["eligible_count"] == 0,
            "Only a verified empty audience, with zero eligible recipients")
    start, end = timestamp(request["start_at"]), timestamp(request["end_at"])
    require(now < start < end <= now + timedelta(days=1),
            "Future start/end within 24 hours required")
    guid(request["native_journey_id"])
    guid(request["segment_id"])
    return {"schema_version": 1, "mode": "manual_activation_review",
            "target": target, "batch_id": batch, "bundle_sha256": inventory,
            "journey_id": blueprint["id"], "blueprint_sha256": digest(blueprint),
            "request": request, "effect": "human_ui_review_only",
            "automatic_publish": False, "automatic_send": False}


def seal(plan):
    return {"plan": plan, "sha256": digest(plan)}


def verify_activation(sealed, bundle, current_request, approved_digest, now=None):
    plan = activation(bundle, current_request, now)
    require(sealed == seal(plan) and sealed["sha256"] == approved_digest,
            "Activation review, target, draft or approval changed")
    return plan


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("draft", "activation", "verify-draft", "verify-activation"))
    p.add_argument("--bundle", required=True, type=Path)
    p.add_argument("--request", required=True, type=Path)
    p.add_argument("--sealed", type=Path)
    p.add_argument("--approved-digest")
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    request = json.loads(a.request.read_text(encoding="utf-8"))
    if a.mode.startswith("verify-"):
        require(a.sealed and a.approved_digest, "Sealed plan and approved digest required")
        sealed = json.loads(a.sealed.read_text(encoding="utf-8"))
        verify = verify_draft if a.mode == "verify-draft" else verify_activation
        result = verify(sealed, a.bundle, request, a.approved_digest)
    else:
        result = seal((draft if a.mode == "draft" else activation)(a.bundle, request))
    value = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if a.out:
        with a.out.open("x", encoding="utf-8") as f:
            f.write(value)
    else:
        print(value)


if __name__ == "__main__":
    main()
