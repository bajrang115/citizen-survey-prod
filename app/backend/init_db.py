import os

import psycopg2


with psycopg2.connect(
    host=os.environ["DB_HOST"],
    port=os.getenv("DB_PORT", "5432"),
    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    sslmode="require",
) as connection:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS citizen_feedback (
                id UUID PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(254) NOT NULL,
                feedback_text VARCHAR(2000) NOT NULL,
                created_at TIMESTAMPTZ NOT NULL
            )
            """
        )
