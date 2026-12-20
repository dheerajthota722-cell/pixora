"""Read-only connectivity and table-key check for Pixora DynamoDB."""
import sys
from aws_dynamodb import AWS_REGION, verify_tables

def main():
    print(f"Checking Pixora DynamoDB in region: {AWS_REGION}")
    results = verify_tables()
    all_ok = True
    for item in results:
        if item["status"] == "ERROR":
            all_ok = False
            print(f"[ERROR] {item['table']}: {item.get('error', 'unknown error')}")
        else:
            match = item["keys_match"]
            all_ok = all_ok and match and item["status"] == "ACTIVE"
            state = "OK" if match and item["status"] == "ACTIVE" else "CHECK"
            print(f"[{state}] {item['table']} | status={item['status']} | keys={item['actual_keys']}")
    if all_ok:
        print("\\nAll eight tables are reachable and their key names match the expected schema.")
        return 0
    print("\\nOne or more tables could not be verified. Fix IAM access or compare the key schema.")
    return 1

if __name__ == "__main__":
    sys.exit(main())
