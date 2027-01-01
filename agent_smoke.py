import json
import urllib.request
from pathlib import Path
from datetime import datetime
import time

MODEL = "qwen3:8b"
URL = "http://localhost:11434/api/chat"

DRONES = {
    "M350": {
        "battery": 25,
        "position": "A-01 southeast",
        "state": "inspecting",
        "source": "Mock"
    },
    "FPV": {
        "battery": 85,
        "state": "standby",
        "source": "Mock"
    },
    "F450": {
        "battery": 90,
        "state": "standby",
        "source": "Mock"
    }
}

WEATHER = {
    "A-01": {
        "temperature_c": 23,
        "wind_speed_ms": 8,
        "weather": "cloudy",
        "source": "Mock"
    }
}

def make_tool(name, description, parameter, values):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {
                    parameter: {
                        "type": "string",
                        "enum": values
                    }
                },
                "required": [parameter]
            }
        }
    }

TOOLS = [
    make_tool(
        "get_drone_status",
        "Query simulated drone status",
        "drone_id",
        ["M350", "FPV", "F450"]
    ),
    make_tool(
        "get_weather_status",
        "Query simulated orchard weather",
        "orchard_id",
        ["A-01"]
    )
]

def execute_tool(name, args):
    if not isinstance(args, dict):
        return {"error": "Invalid arguments"}

    if name == "get_drone_status":
        return DRONES.get(
            args.get("drone_id"),
            {"error": "Unknown drone"}
        )

    if name == "get_weather_status":
        return WEATHER.get(
            args.get("orchard_id"),
            {"error": "Unknown orchard"}
        )

    return {"error": "Unauthorized tool"}

def chat(messages):
    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": TOOLS,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0,
            "num_ctx": 4096
        }
    }

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    messages = [
        {
            "role": "system",
            "content": (
                "You are a drone management agent. "
                "Use tools to obtain data. "
                "All data is simulated. "
                "Do not invent information. "
                "Do not issue flight commands. "
                "Provide advice in Chinese and identify Mock data."
            )
        },
        {
            "role": "user",
            "content": (
                "Query M350 status and A-01 orchard weather. "
                "Explain whether operator review is needed."
            )
        }
    ]

    records = []
    start = time.perf_counter()
    completed = False

    print(f"Model: {MODEL}")
    print("Mode: Mock / Non-thinking")

    try:
        for step in range(1, 5):
            print(f"\n--- Agent Step {step} ---")

            response = chat(messages)
            records.append(response)

            duration = response.get("total_duration", 0) / 1e9
            print(f"Response time: {duration:.3f}s")

            message = response["message"]
            messages.append(message)

            calls = message.get("tool_calls") or []

            if not calls:
                print("\nFinal response:")
                print(message.get("content", ""))
                completed = True
                break

            for call in calls:
                function = call["function"]
                name = function["name"]
                args = function.get("arguments", {})

                print(f"Tool: {name}")
                print(f"Arguments: {args}")

                result = execute_tool(name, args)
                print(f"Result: {result}")

                messages.append({
                    "role": "tool",
                    "tool_name": name,
                    "content": json.dumps(
                        result,
                        ensure_ascii=False
                    )
                })

        if not completed:
            print("Stopped: maximum agent steps reached.")

    except Exception as exc:
        print(f"Error: {exc}")
        records.append({"error": str(exc)})

    elapsed = time.perf_counter() - start

    result_dir = Path(__file__).parent / "results"
    result_dir.mkdir(exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output = result_dir / f"smoke_{stamp}.json"

    output.write_text(
        json.dumps({
            "model": MODEL,
            "mock": True,
            "completed": completed,
            "elapsed_seconds": elapsed,
            "messages": messages,
            "responses": records
        }, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"\nTotal elapsed: {elapsed:.3f}s")
    print(f"Completed: {completed}")
    print(f"Saved: {output}")

if __name__ == "__main__":
    main()

