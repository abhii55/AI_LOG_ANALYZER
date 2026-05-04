import requests

def explain_threat(threat):
    attack_type = threat.get("type", "Brute Force Attack")
    attempts = threat.get("attempts", 0)

    # Risk logic
    if attempts >= 10:
        risk = "High"
    elif attempts >= 5:
        risk = "Medium"
    else:
        risk = "Low"

    # ✅ Clean fixed explanation (no AI confusion)
    explanation = "Multiple failed login attempts indicate a brute-force attack where an attacker is trying to guess passwords to gain unauthorized access."

    # Optional AI enrichment (can fail safely)
    prompt = "Give 3 short mitigation steps for a brute-force login attack."

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "tinyllama",
                "prompt": prompt,
                "stream": False
            }
        )

        result = response.json()
        text = result.get("response", "")

        # Extract actions from AI
        actions = []
        for line in text.split("\n"):
            if any(word in line.lower() for word in ["block", "lockout", "password", "mfa"]):
                actions.append(line.strip())

        # fallback if AI gives garbage
        if len(actions) < 3:
            actions = [
                "Block the suspicious IP address",
                "Enable account lockout policy",
                "Use strong passwords and multi-factor authentication"
            ]

    except:
        actions = [
            "Block the suspicious IP address",
            "Enable account lockout policy",
            "Use strong passwords and multi-factor authentication"
        ]

    return {
        "attack": attack_type,
        "risk": risk,
        "explanation": explanation,
        "actions": actions[:3]
    }


# 🔍 Test
if __name__ == "__main__":
    test_threat = {
        "ip": "192.168.1.10",
        "attempts": 5,
        "type": "Brute Force Attack"
    }

    output = explain_threat(test_threat)

    print("\n=== AI ANALYSIS ===\n")
    print("Attack Type:", output["attack"])
    print("Risk Level:", output["risk"])
    print("Explanation:", output["explanation"])
    print("Recommended Actions:")
    for a in output["actions"]:
        print("-", a)