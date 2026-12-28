"""Run the 60,000-seat stadium ingress + 30-min cellular outage benchmark."""
import json
from roamgate.replay import run_60k_replay

if __name__ == "__main__":
    result = run_60k_replay()
    print(json.dumps(result, indent=2))
