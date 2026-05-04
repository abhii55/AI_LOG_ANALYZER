import re

def parse_logs(file_path):
    logs = []

    with open(file_path, "r") as file:
        for line in file:
            log = {}

            # Extract IP
            ip_match = re.search(r'\d+\.\d+\.\d+\.\d+', line)
            log["ip"] = ip_match.group() if ip_match else None

            # Detect action
            if "Failed password" in line:
                log["status"] = "failed"
            elif "Accepted password" in line:
                log["status"] = "success"
            else:
                log["status"] = "unknown"

            log["raw"] = line.strip()
            logs.append(log)

    return logs
if __name__ == "__main__":
    data = parse_logs("data/logs.txt")
    for d in data:
        print(d)