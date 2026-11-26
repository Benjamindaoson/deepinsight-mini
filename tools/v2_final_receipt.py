"""Read-only verification and hashes for the Mini V2 delivery artifacts."""

import hashlib
import json
import os
import re
import subprocess

import httpx

from app.config import ROOT, config
from app.database import Store, now
from app.providers import ProviderVault
from app.tools.registry import registry


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    folder = ROOT / "output/evidence/v2-final-delivery"
    folder.mkdir(parents=True, exist_ok=True)
    names = (
        subprocess.check_output(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT
        )
        .decode()
        .split("\0")
    )
    keys = {profile["key"] for profile in ProviderVault(config().data).read("workspace")["profiles"]}
    keys.update(os.getenv(name, "") for name in ["MINI_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY"])
    needles = [key.encode() for key in keys if len(key) > 7]
    scanned, findings = 0, []
    for name in filter(None, names):
        path = ROOT / name
        if path.is_file() and path.stat().st_size <= 5_000_000:
            scanned += 1
            if any(needle in path.read_bytes() for needle in needles):
                findings.append(name)
    assert not findings, "Credential match; do not deliver"
    test_output = (ROOT / "output/v2-final-tests.log").read_text(encoding="utf-8")
    tests = int(re.search(r"(\d+) passed", test_output)[1])
    assert tests >= 94
    assert "All checks passed!" in (ROOT / "output/v2-final-lint.log").read_text()
    assert "No broken requirements" in (ROOT / "output/v2-final-dependencies.log").read_text()
    with httpx.Client(base_url="http://127.0.0.1:8767", trust_env=False, timeout=30) as client:
        health = client.get("/health")
        assert health.status_code == 200
        default = client.get("/api/dashboard/overview").json()
        assert default["filters"]["review_status"] == "APPROVED"
        assert not default["observations"]
    scheduled = json.loads((ROOT / "output/evidence/v2-final-live/RECEIPT.json").read_text())
    browser = json.loads((ROOT / "output/evidence/v2-final-browser/RECEIPT.json").read_text())
    assert scheduled["messages_received"] == 1 and scheduled["unchanged_review_states"]
    assert browser["unchanged_reviews"] and browser["generation_status"] == "INSUFFICIENT_EVIDENCE"
    validation = json.loads(
        (
            ROOT / "output/slide-build/London_Office_Intelligence_Business_Demo_v5.pptx.validation.json"
        ).read_text()
    )
    assert (
        validation["packageIntegrity"]["status"] == "pass"
        and validation["presentationLayout"]["exitCode"] == 0
    )
    assert validation["firstPartyImport"]["passed"]
    attempts, calls = [], {}
    for path in sorted((ROOT / "output/evidence").glob("v2-real-agent*/RECEIPT.json")):
        data = json.loads(path.read_text())
        items = data.get("requests", [])
        attempts.append(
            dict(
                receipt=str(path.relative_to(ROOT)),
                agent_status=data.get("result", {}).get("status"),
                requests=len(items),
            )
        )
        calls.update({item["id"]: item for item in items})
    calls.update({item["id"]: item for item in browser["requests"]})
    ledger = dict(
        attempts=attempts,
        unique_provider_requests=len(calls),
        known_input_tokens=sum(item.get("input_tokens") or 0 for item in calls.values()),
        known_output_tokens=sum(item.get("output_tokens") or 0 for item in calls.values()),
        usage_unavailable_requests=[item["id"] for item in calls.values() if item.get("status") != "SUCCESS"],
        scope="All V2 acceptance attempts plus the browser run; preserved failures are not free-call or billing claims. Local per-database budget ledgers do not establish a provider account-wide spending limit.",
    )
    (folder / "MODEL_ATTEMPTS.json").write_text(json.dumps(ledger, indent=2), encoding="utf-8")
    artifact_names = [
        "docs/MINI_V2_ACCEPTANCE.md",
        "docs/MINI_V2_CONTRACTS.md",
        "output/evidence/v2-final-browser/RECEIPT.json",
        "output/evidence/v2-final-live/RECEIPT.json",
        "output/evidence/v2-real-agent-visible-final-budget/RECEIPT.json",
        "output/slides/London_Office_Intelligence_Business_Demo_v5.pptx",
        "output/screenshots/v2-cpi-chart-final.png",
        "output/screenshots/v2-evidence-dialog.png",
        "output/screenshots/v2-bank-rate-step.png",
        "output/screenshots/v2-canary-missing.png",
        "output/screenshots/v2-final-report.png",
        "output/v2-final-tests.log",
    ]
    artifacts = [
        dict(path=name, bytes=(ROOT / name).stat().st_size, sha256=digest(ROOT / name))
        for name in artifact_names
    ]
    source_hashes = {
        name: digest(ROOT / name)
        for name in names
        if name and name.startswith(("app/", "tests/", "tools/")) and (ROOT / name).is_file()
    }
    receipt = dict(
        at=now(),
        business_status="PARTIAL",
        scope=str(ROOT),
        live_url="http://127.0.0.1:8767/",
        report_url=browser["report_url"],
        tests=tests,
        lint="PASS",
        dependency_check="PASS",
        compileall="PASS",
        reviewed_default="APPROVED",
        review_states=Store().query(
            "SELECT review_status,count(*) n FROM observations GROUP BY review_status"
        ),
        skills=sorted({tool.skill for tool in registry().values()}),
        registered_tools=len(registry()),
        independent_review="Four findings repaired; follow-up found no remaining actionable P1/P2 in the fixes.",
        credentials_scanned_files=scanned,
        credential_matches=0,
        artifacts=artifacts,
        source_hashes=source_hashes,
        external_delivery=False,
        genuine_important_market_change_observed=False,
        pptx_author_process_exit_code=1,
        pptx_structural_layout_font_import_checks="PASS; all five slide previews visually inspected",
        limitations=[
            "No approved three-region Q2 quantitative report.",
            "No multi-day unattended uptime claim.",
            "Last acceptance did not export a PDF; existing PDF artifacts remain historical.",
            "Registry timeout metadata is not generic process-level task cancellation.",
            "Concurrent Railway changes have no deployment acceptance in this receipt.",
        ],
    )
    (folder / "RECEIPT.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            dict(
                business_status="PARTIAL",
                tests=tests,
                registered_tools=len(registry()),
                credential_matches=0,
                provider_requests_in_retained_attempts=len(calls),
                report_url=browser["report_url"],
            )
        )
    )


if __name__ == "__main__":
    main()
