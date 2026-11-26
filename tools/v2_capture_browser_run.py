"""Capture an already completed real browser run; never invoke a model again."""

import hashlib
import json
import re
from pathlib import Path

import httpx

from app.agent import validate_answer
from app.config import ROOT
from app.database import Store, now
from app.skills.report import evidence_warning
from app.tools.contracts import document


def main():
    folder = ROOT / "output/evidence/v2-final-browser"
    folder.mkdir(parents=True, exist_ok=True)
    receipt_path = folder / "RECEIPT.json"
    if receipt_path.exists():
        raise SystemExit("Preserve the existing receipt; use a separate revision")
    store = Store()
    run = store.one("SELECT * FROM agent_runs WHERE id='e124c96314a74da1abb6aebfabe5fc5b'")
    assert run and run["status"] == "SUCCESS"
    answer = validate_answer(store, json.loads(run["output"]))
    assert len(answer["claims"]) == 3
    trace = json.loads(run["trace"])
    actual_tools = [step["skill"] for step in trace if step.get("skill")]
    originals = []
    for identity in sorted({claim["document_id"] for claim in answer["claims"]}):
        original = document(store, identity)
        originals.append({k: original[k] for k in ["id", "title", "url", "published_at", "raw_hash"]})
    calls = store.query(
        "SELECT id,model,status,input_tokens,output_tokens,latency FROM model_calls WHERE at>=? AND at<=? AND model='gpt-5.6-terra'",
        (run["started_at"], run["finished_at"]),
    )
    assert len(calls) == 4 and len(actual_tools) == 6
    with httpx.Client(base_url="http://127.0.0.1:8767", trust_env=False, timeout=45) as client:
        home = client.get("/")
        token = re.search(r'name="csrf-token" content="([^"]+)"', home.text)[1]
        saved = client.post("/api/reports", json={"agent_run_id": run["id"]}, headers={"X-CSRF-Token": token})
        saved.raise_for_status()
        report_id = saved.json()["report_id"]
        response = client.get("/reports/" + report_id)
        assert response.status_code == 200 and "INSUFFICIENT_EVIDENCE" in response.text
        assert "Research mandate" in response.text
        default = client.get("/api/dashboard/overview").json()
        missing = client.get(
            "/api/dashboard/overview",
            params={"geography": "Canary Wharf", "metric": "vacancy_rate", "status": "ALL"},
        ).json()
        assert default["filters"]["review_status"] == "APPROVED" and not missing["observations"]
    report = store.one("SELECT * FROM reports WHERE id=?", (report_id,))
    data = json.loads(report["data"])
    assert not evidence_warning(store, data)
    reviews = store.query("SELECT id,review_status,reviewer,review_reason FROM observations ORDER BY id")
    review_digest = hashlib.sha256(json.dumps(reviews, sort_keys=True).encode()).hexdigest()
    baseline = json.loads((ROOT / "output/evidence/v2-final-live/BASELINE.json").read_text())
    assert review_digest == baseline["review_digest"]
    receipt = dict(
        at=now(),
        status="PASS_REAL_BROWSER_AGENT_AND_SAVED_HTML",
        agent_run_id=run["id"],
        question=run["question"],
        provider="ToAPIs",
        model="gpt-5.6-terra",
        requests=calls,
        actual_tools=actual_tools,
        accepted_claims=answer["claims"],
        originals=originals,
        report_id=report_id,
        report_url="http://127.0.0.1:8767/reports/" + report_id,
        html_path=report["html_path"],
        html_sha256=hashlib.sha256(Path(report["html_path"]).read_bytes()).hexdigest(),
        generation_status=data["generation_status"],
        ai_status=data["ai_status"],
        unchanged_reviews=True,
        review_digest=review_digest,
        default_review_status="APPROVED",
        canary_wharf_vacancy="MISSING",
        new_model_calls_by_capture_script=0,
        limitations=[
            "Real model success does not approve quantitative evidence.",
            "No verified three-region Q2 ranking or important real market change is claimed.",
        ],
    )
    receipt_path.write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            dict(
                status=receipt["status"],
                report_url=receipt["report_url"],
                actual_tools=len(actual_tools),
                accepted_claims=len(answer["claims"]),
            )
        )
    )


if __name__ == "__main__":
    main()
