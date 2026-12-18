from fastapi.testclient import TestClient

import app.main as main
from app.main import app


client = TestClient(app)


def test_root_endpoint_returns_running_status():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "InfoJoy Email Intelligence API is running",
        "status": "active"
    }


def test_health_endpoint_returns_healthy_status():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_analyze_email_returns_processed_result_without_embedding(monkeypatch):
    def mock_process_email(**kwargs):
        return {
            "email_id": kwargs["email_id"],
            "customer_id": kwargs["customer_id"],
            "sender": kwargs["sender"],
            "subject": kwargs["subject"],
            "body": kwargs["body"],
            "processed_at": "2026-12-17T00:00:00+00:00",
            "entities": [
                {
                    "text": "$5000",
                    "label": "price",
                    "start": 45,
                    "end": 50,
                    "score": 0.75
                }
            ],
            "embedding": [0.1, 0.2, 0.3],
            "embedding_dimensions": 3,
            "processing_status": "completed"
        }

    monkeypatch.setattr(main, "process_email", mock_process_email)

    response = client.post(
        "/api/v1/email/analyze",
        json={
            "email_id": "EMAIL_TEST",
            "customer_id": "CUSTOMER_TEST",
            "sender": "buyer@example.com",
            "subject": "Enterprise pricing",
            "body": "Please share the enterprise pricing."
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["email_id"] == "EMAIL_TEST"
    assert data["processing_status"] == "completed"
    assert data["embedding_dimensions"] == 3
    assert data["entities"][0]["label"] == "price"
    assert "embedding" not in data


def test_analyze_email_rejects_missing_required_fields():
    response = client.post(
        "/api/v1/email/analyze",
        json={"body": "Missing email and customer IDs"}
    )

    assert response.status_code == 422


def test_analyze_email_returns_500_when_processing_fails(monkeypatch):
    def mock_process_email(**kwargs):
        raise RuntimeError("processing unavailable")

    monkeypatch.setattr(main, "process_email", mock_process_email)

    response = client.post(
        "/api/v1/email/analyze",
        json={
            "email_id": "EMAIL_TEST",
            "customer_id": "CUSTOMER_TEST",
            "body": "Test email"
        }
    )

    assert response.status_code == 500
    assert "processing unavailable" in response.json()["detail"]


def test_insights_endpoint_returns_discovered_insights(monkeypatch):
    expected = {
        "total_emails": 2,
        "unique_customers": 2,
        "insights": [
            {
                "type": "recurring_entity",
                "label": "price",
                "value": "pricing",
                "email_count": 2,
                "evidence": []
            }
        ]
    }

    monkeypatch.setattr(main, "discover_insights", lambda: expected)

    response = client.get("/api/v1/insights")

    assert response.status_code == 200
    assert response.json() == expected


def test_insights_summary_returns_summary_and_supporting_insights(monkeypatch):
    insights = {
        "total_emails": 2,
        "unique_customers": 1,
        "insights": [
            {
                "type": "recurring_entity",
                "label": "price",
                "value": "pricing",
                "email_count": 2,
                "evidence": []
            }
        ]
    }

    monkeypatch.setattr(main, "discover_insights", lambda: insights)

    import app.summarizer as summarizer

    monkeypatch.setattr(
        summarizer,
        "generate_insight",
        lambda prompt: "Two emails reference pricing."
    )

    response = client.post(
        "/api/v1/insights/summary",
        json={"max_insights": 10}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total_emails"] == 2
    assert data["summary"] == "Two emails reference pricing."
    assert data["supporting_insights"] == insights["insights"]


def test_insights_summary_returns_404_when_no_insights_exist(monkeypatch):
    monkeypatch.setattr(
        main,
        "discover_insights",
        lambda: {
            "total_emails": 0,
            "insights": [],
            "message": "No processed emails found."
        }
    )

    response = client.post(
        "/api/v1/insights/summary",
        json={"max_insights": 10}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "No insights available to summarize."


def test_insights_summary_rejects_out_of_range_max_insights():
    response = client.post(
        "/api/v1/insights/summary",
        json={"max_insights": 31}
    )

    assert response.status_code == 422
