import os

class Config:
    # Reads from environment variables so your Railway password
    # never has to live in a file you might accidentally share/commit.
    #
    # For local testing without a real DB, set:
    #   DATABASE_URL=sqlite:///local_test.db
    #
    # For your real Railway MySQL database, set (see .env.example):
    #   DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@hayabusa.proxy.rlwy.net:45809/Polymarket

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///local_test.db"  # safe default so the app still boots without config
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
