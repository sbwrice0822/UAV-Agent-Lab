import json
import urllib.request
from datetime import datetime
from pathlib import Path
from agent_smoke import MODEL, URL, DRONES, WEATHER
from safety_rules import assess_mock_risk

CAPABILITIES = {
    "M350": ["survey", "mapping"],
    "FPV": ["close_range_inspection"],
    "F450": ["development_platform"]
}

SCHEMA = {
    "type": "object",
    "properties": {
        "task_type": {
            "type": "string",
            "enum": ["close_range_inspection"]
        },
        "target_area": {
            "type": "string",
            "enum": ["A-01"]
        },
        "recommended_drone": {
            "type": "string",
            "enum": ["M350", "FPV", "F450", "NONE"]
        },
        "trigger_device": {
            "type": "string",
            "enum": ["M350"]
        },
        "reason": {"type": "string"}
    },
    "required": [
        "task_type",
        "target_area",
        "recommended_drone",
        "trigger_device",
        "reason"
    ],
    "additionalProperties": False
}

context = {
    "source": "Mock",
    "devices": DRONES,
    "capabilities": CAPABILITIES,
    "weather": WEATHER,
    "event": {
        "trigger_device": "M350",
        "target_area": "A-01",
        "finding": "suspected leaf abnormality",
        "required_task": "close_range_inspection"
    }
}

payload = {
    "model": MODEL,
    "stream": False,
    "think": False,
    "format": SCHEMA,
    "options": {
        "temperature": 0,
        "num_ctx": 4096
    },
    "messages": [
        {
            "role": "system",
            "content": (
                "You are a simulated drone task planning agent. "
                "Select a suitable standby drone based on its "
                "declared capabilities, not battery alone. "
                "Select a candidate for future human review, "
                "not immediate flight. "
                "Do not approve or execute any task. "
                "Return the requested JSON structure."
            )
        },
        {
            "role": "user",
            "content": json.dumps(context)
        }
    ]
}

request = urllib.request.Request(
    URL,
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

opener = urllib.request.build_opener(
    urllib.request.ProxyHandler({})
)

with opener.open(request, timeout=120) as response:
    raw = json.loads(response.read().decode("utf-8"))

proposal = json.loads(raw["message"]["content"])

candidate = proposal.get("recommended_drone")

eligible = [
    name for name, capabilities in CAPABILITIES.items()
    if "close_range_inspection" in capabilities
    and DRONES[name].get("state") == "standby"
]

valid = (
    proposal.get("task_type") == "close_range_inspection"
    and proposal.get("target_area") == "A-01"
    and proposal.get("trigger_device") == "M350"
    and candidate in eligible
    and isinstance(proposal.get("reason"), str)
)

weather = WEATHER["A-01"]

origin_risk = assess_mock_risk(
    DRONES["M350"],
    weather
)

candidate_risk = assess_mock_risk(
    DRONES.get(candidate, {}),
    weather
)

result = {
    "source": "Mock",
    "task_id": datetime.now().strftime("TASK_%Y%m%d_%H%M%S"),
    "proposal": proposal,
    "proposal_valid": valid,
    "origin_risk": origin_risk,
    "candidate_risk": candidate_risk,
    "status": (
        "HUMAN_REVIEW_REQUIRED"
        if valid else "PROPOSAL_REJECTED"
    ),
    "approval_granted": False,
    "flight_command_allowed": False,
    "model_duration_seconds": raw.get("total_duration", 0) / 1e9
}

print(json.dumps(result, indent=2, ensure_ascii=False))

folder = Path(__file__).parent / "results"
folder.mkdir(exist_ok=True)

path = folder / f"{result['task_id']}.json"
path.write_text(
    json.dumps(
        {"result": result, "raw_response": raw},
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print(f"\nSaved: {path}")
