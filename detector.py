from collections import defaultdict
from parser import parse_logs

def detect_threats(parsed_logs):
    ip_fail_count = defaultdict(int)
    threats = []

    for log in parsed_logs:
        if log["status"] == "failed":
            ip_fail_count[log["ip"]] += 1

    for ip, count in ip_fail_count.items():
        if count >= 3:
            threats.append({
                "ip": ip,
                "type": "Brute Force Attack",
                "attempts": count
            })

    return threats


# Test block
if __name__ == "__main__":
    logs = parse_logs("data/logs.txt")
    threats = detect_threats(logs)
    print(threats)