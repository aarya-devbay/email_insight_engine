import json
from pathlib import Path


CASES_FILE = Path(__file__).with_name("api_showcase_cases.json")


def load_cases():
    with CASES_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def print_case(case):
    print("=" * 72)
    print(f"Name: {case['name']}")
    print(f"Method: {case['method']}")
    print(f"Endpoint: http://127.0.0.1:8000{case['path']}")

    if "body" in case:
        print("Copy this JSON into the Swagger or Postman request body:")
        print(json.dumps(case["body"], indent=2))

    if case["method"] == "GET":
        print("Request body: none")


def main():
    cases = load_cases()

    print("INFOJOY API SHOWCASE CASES")
    print("Start the API with:")
    print("uvicorn app.main:app --host 127.0.0.1 --port 8000")

    print("\nGET ENDPOINTS")
    for case in cases["get_endpoints"]:
        print_case(case)

    print("\nPOST /api/v1/email/analyze")
    for case in cases["analyze_email"]:
        print_case(case)

    print("\nPOST /api/v1/insights/summary")
    for case in cases["insights_summary"]:
        print_case(case)


if __name__ == "__main__":
    main()
