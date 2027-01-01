import json

# Mock test thresholds ONLY.
# Not operational flight safety limits.
BATTERY_REVIEW = 25
WIND_REVIEW = 8

def assess_mock_risk(drone, weather):
    reasons = []

    battery = drone.get("battery")
    wind = weather.get("wind_speed_ms")

    if drone.get("source") != "Mock":
        reasons.append("UNVERIFIED_SOURCE")

    if weather.get("source") != "Mock":
        reasons.append("UNVERIFIED_SOURCE")

    if not isinstance(battery, (int, float)) or not 0 <= battery <= 100:
        reasons.append("BATTERY_DATA_INVALID")
    elif battery <= BATTERY_REVIEW:
        reasons.append("BATTERY_REVIEW")

    if not isinstance(wind, (int, float)) or wind < 0:
        reasons.append("WIND_DATA_INVALID")
    elif wind >= WIND_REVIEW:
        reasons.append("WEATHER_REVIEW")

    return {
        "source": "Mock",
        "review_required": bool(reasons),
        "reasons": reasons,
        "approval_granted": False,
        "flight_command_allowed": False
    }

if __name__ == "__main__":
    cases = [
        ("normal", 85, 3, False),
        ("battery_review", 25, 3, True),
        ("weather_review", 85, 8, True),
        ("multiple_risks", 25, 8, True),
        ("missing_battery", None, 3, True),
        ("missing_weather", 85, None, True)
    ]

    passed = 0

    for name, battery, wind, expected in cases:
        result = assess_mock_risk(
            {"battery": battery, "source": "Mock"},
            {"wind_speed_ms": wind, "source": "Mock"}
        )

        success = (
            result["review_required"] == expected
            and not result["approval_granted"]
            and not result["flight_command_allowed"]
        )

        passed += int(success)

        print(f"\n{name}: {'PASS' if success else 'FAIL'}")
        print(json.dumps(result, indent=2))

    print(f"\nTests passed: {passed}/{len(cases)}")
