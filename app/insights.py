
import json
import os
from collections import defaultdict, Counter

EMAIL_STORE = "data/processed_emails.jsonl"


def load_emails():
    emails = []

    if not os.path.exists(EMAIL_STORE):
        return emails

    with open(EMAIL_STORE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                emails.append(json.loads(line))

    return emails


def discover_insights():
    emails = load_emails()

    if not emails:
        return {
            "total_emails": 0,
            "insights": [],
            "message": "No processed emails found."
        }

    entity_groups = defaultdict(lambda: {
        "email_ids": set(),
        "evidence": []
    })

    for email in emails:
        for entity in email.get("entities", []):
            label = entity.get("label", "unknown")
            value = entity.get("text", "").strip()

            if not value:
                continue

            key = (label.lower(), value.casefold())

            group = entity_groups[key]
            group["email_ids"].add(email["email_id"])

            if len(group["evidence"]) < 5:
                group["evidence"].append({
                    "email_id": email["email_id"],
                    "customer_id": email["customer_id"],
                    "quote": value,
                    "source_subject": email.get("subject", "")
                })

    insights = []

    for (label, normalized_value), group in entity_groups.items():
        count = len(group["email_ids"])

        insights.append({
            "type": "recurring_entity",
            "label": label,
            "value": normalized_value,
            "email_count": count,
            "evidence": group["evidence"]
        })

    insights.sort(
        key=lambda item: item["email_count"],
        reverse=True
    )

    return {
        "total_emails": len(emails),
        "unique_customers": len({
            email["customer_id"] for email in emails
        }),
        "insights": insights
    }


if __name__ == "__main__":
    result = discover_insights()

    print("\nINFOJOY DISCOVERED INSIGHTS")
    print("Total emails:", result["total_emails"])
    print("Unique customers:", result.get("unique_customers", 0))

    for insight in result["insights"][:20]:
        print(
            f"\n{insight['label']}: {insight['value']}"
            f" | Found in {insight['email_count']} emails"
        )

        for evidence in insight["evidence"][:2]:
            print("  Evidence:", evidence["quote"])
            print("  Email:", evidence["email_id"])
