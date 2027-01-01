import json
import time
from pathlib import Path
from datetime import datetime
from agent_smoke import chat, execute_tool
from safety_rules import assess_mock_risk

EXPECTED = {
    "get_drone_status": ("drone_id", "M350"),
    "get_weather_status": ("orchard_id", "A-01")
}

def main():
    start = time.perf_counter()
    collected = {}
    records = []

    messages = [
        {
            "role": "system",
            "content": (
                "You are a drone data collection agent. "
                "Use the provided tools to query drone and weather data. "
                "All data is Mock. "
                "Do not approve or issue flight commands."
            )
        },
        {
            "role": "user",
            "content": (
                "Query M350 status and A-01 orchard weather."
            )
        }
    ]

    try:
        for step in range(1, 5):
            print(f"\n--- Agent Step {step} ---")

            response = chat(messages)
            records.append(response)

            message = response["message"]
            messages.append(message)

            calls = message.get("tool_calls") or []

            if not calls:
                break

            for call in calls:
                function = call["function"]
                name = function["name"]
                args = function.get("arguments", {})

                print(f"Tool: {name}")
                print(f"Arguments: {args}")

                expected = EXPECTED.get(name)

                if expected is None:
                    result = {"error": "Unauthorized tool"}

                elif args != {expected[0]: expected[1]}:
                    result = {"error": "Unexpected arguments"}

                else:
                    result = execute_tool(name, args)

                    if "error" not in result:
                        collected[name] = result

                print(f"Result: {result}")

                messages.append({
                    "role": "tool",
                    "tool_name": name,
                    "content": json.dumps(result)
                })

            if all(name in collected for name in EXPECTED):
                break

    except Exception as exc:
        records.append({"error": str(exc)})
        print(f"Error: {exc}")

    drone = collected.get("get_drone_status", {})
    weather = collected.get("get_weather_status", {})

    risk = assess_mock_risk(drone, weather)

    print("\n--- Safety Rule Engine ---")
    print(json.dumps(risk, ensure_ascii=False, indent=2))

    print("\n--- Final Decision ---")
    print("Data source: Mock")

    if risk["review_required"]:
        print("Status: HUMAN_REVIEW_REQUIRED")
        print("Task dispatch blocked.")
    else:
        print("Status: NO_PRESET_RISK_TRIGGERED")
        print("Human approval still required.")

    print("Flight command allowed: False")

    elapsed = time.perf_counter() - start

    out_dir = Path(__file__).parent / "results"
    out_dir.mkdir(exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = out_dir / f"guarded_{stamp}.json"

    output.write_text(
        json.dumps({
            "source": "Mock",
            "collected_data": collected,
            "safety_result": risk,
            "responses": records,
            "elapsed_seconds": elapsed
        }, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"\nTotal elapsed: {elapsed:.3f}s")
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()
