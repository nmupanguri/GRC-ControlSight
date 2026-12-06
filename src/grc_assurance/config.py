import os
from urllib.parse import quote
from dotenv import load_dotenv

load_dotenv()

MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "sakila")
MYSQL_USERNAME = os.getenv("MYSQL_USERNAME")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_OWNER = os.getenv("GITHUB_OWNER", "")
GITHUB_REPOSITORY = os.getenv("GITHUB_REPOSITORY", "")
GITHUB_API_URL = os.getenv("GITHUB_API_URL", "https://api.github.com")

GRC_ASSURANCE_SCHEMA = "grc_assurance"

def validate_config():
    """Validate that required configuration is present."""
    if not MYSQL_USERNAME or not MYSQL_PASSWORD:
        raise ValueError("MYSQL_USERNAME and MYSQL_PASSWORD must be configured in .env")
    return True

def get_sakila_connection_string():
    """Return SQLAlchemy connection string for Sakila (read-only)."""
    escaped_password = quote(MYSQL_PASSWORD, safe='')
    return f"mysql+pymysql://{MYSQL_USERNAME}:{escaped_password}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"

def get_assurance_connection_string():
    """Return SQLAlchemy connection string for grc_assurance schema."""
    escaped_password = quote(MYSQL_PASSWORD, safe='')
    return f"mysql+pymysql://{MYSQL_USERNAME}:{escaped_password}@{MYSQL_HOST}:{MYSQL_PORT}/{GRC_ASSURANCE_SCHEMA}"
