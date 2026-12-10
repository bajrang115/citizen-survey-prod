import os
import uuid
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field
import psycopg2

app = FastAPI(title="Citizen Education Survey API")


class FeedbackIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    message: str = Field(..., min_length=1, max_length=2000)


def db_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        sslmode="require",
    )


@app.get("/healthz")
def healthz():
    return {"status": "healthy"}


@app.post("/api/feedback", status_code=201)
def create_feedback(item: FeedbackIn):
    record_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc)
    try:
        with db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO citizen_feedback (id, full_name, email, feedback_text, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        record_id,
                        item.name.strip(),
                        item.email.lower(),
                        item.message.strip(),
                        created_at,
                    ),
                )
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unable to store feedback") from exc

    return {"status": "recorded", "reference_id": record_id}
