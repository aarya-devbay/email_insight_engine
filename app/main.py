import traceback
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.processor import process_email
from app.insights import discover_insights

app = FastAPI(
    title="InfoJoy Email Intelligence API",
    description="Local CPU-based email intelligence engine",
    version="1.0.0"
)


class EmailRequest(BaseModel):
    email_id: str
    customer_id: str
    body: str
    subject: str = ""
    sender: str = ""


class InsightSummaryRequest(BaseModel):
    max_insights: int = Field(default=10, ge=1, le=30)


@app.get("/")
def home():
    return {
        "message": "InfoJoy Email Intelligence API is running",
        "status": "active"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/v1/email/analyze")
def analyze_email(request: EmailRequest):
    try:
        result = process_email(
            email_id=request.email_id,
            customer_id=request.customer_id,
            body=request.body,
            subject=request.subject,
            sender=request.sender
        )

        # Do not send the full embedding to the API client.
        result.pop("embedding", None)

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.get("/api/v1/insights")
def get_insights():
    return discover_insights()



@app.post("/api/v1/insights/summary")
def summarize_insights(request: InsightSummaryRequest):
    try:
        print("\n========== QWEN SUMMARY REQUEST ==========")

        result = discover_insights()

        print("Emails found:", result["total_emails"])
        print("Insights found:", len(result["insights"]))

        selected = result["insights"][:request.max_insights]

        if not selected:
            raise HTTPException(
                status_code=404,
                detail="No insights available to summarize."
            )

        from app.summarizer import generate_insight

        prompt = (
            "Summarize these email intelligence findings. "
            "Use only the supplied evidence. "
            "Do not invent facts or trends.\n\n"
            f"{selected}"
        )

        print("Calling Qwen...")

        summary = generate_insight(prompt)

        print("Qwen summary generated successfully.")

        return {
            "total_emails": result["total_emails"],
            "summary": summary,
            "supporting_insights": selected
        }

    except HTTPException:
        raise

    except Exception as error:
        print("\n========== QWEN ERROR ==========")
        print("Exception type:", type(error).__name__)
        print("Exception:", repr(error))
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"{type(error).__name__}: {repr(error)}"
        )

