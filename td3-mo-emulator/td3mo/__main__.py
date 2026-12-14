import argparse
import json
from . import capabilities

def main():
    parser = argparse.ArgumentParser(description="TD-3-MO headless infrastructure")
    parser.add_argument("command", choices=["capabilities"])
    parser.parse_args()
    print(json.dumps(capabilities(), sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
