import tempfile
from pathlib import Path

from claims_intake.session import ClaimSession
from claims_intake.tools import make_executor

session = ClaimSession(
    claim_id="TEST-001",
    policy_id="POL-1",
    run_dir=Path(tempfile.mkdtemp()),
    policies={},
    clarification_responses={}
)

execute = make_executor(session)

print("CLASSIFICATION:")
print(execute("classify_claim", {
    "claim_type": "property_damage",
    "confidence": 0.9,
    "rationale": "fire"
}))

print("SEVERITY:")
print(execute("assess_severity", {
    "severity": "high",
    "rationale": "kitchen destroyed"
}))

print("ROUTING:")
print(execute("route_to_adjuster", {
    "queue": "property_damage",
    "claim_summary": "kitchen fire"
}))