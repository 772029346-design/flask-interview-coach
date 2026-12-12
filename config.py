import os

DB_CONFIG = (
    os.getenv("DB_HOST", "localhost"),
    int(os.getenv("DB_PORT", "3306")),
    os.environ["DB_USER"],
    os.environ["DB_PASSWORD"],
    os.getenv("DB_NAME", "interview_coach"),
)
