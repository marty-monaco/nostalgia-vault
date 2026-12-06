"""Runtime configuration from environment variables / Cloud Run secrets."""
import logging
import os

logger = logging.getLogger(__name__)


def _value(key: str) -> str | None:
    value = os.environ.get(key)
    return value.strip() if value and value.strip() else None


def resolve_gemini_key() -> str | None:
    key = _value("GEMINI_API_KEY")
    if not key:
        logger.warning("GEMINI_API_KEY is not configured.")
    return key


def resolve_supabase_credentials() -> tuple[str | None, str | None]:
    url = _value("SUPABASE_URL")
    key = _value("SUPABASE_KEY")
    return url, key


def resolve_email_credentials() -> tuple[str | None, str | None, str | None]:
    return (
        _value("EMAIL_SENDER"),
        _value("EMAIL_RECEIVER"),
        _value("EMAIL_APP_PASSWORD"),
    )


def resolve_admin_password() -> str:
    return _value("ADMIN_PASSWORD") or "__UNCONFIGURED__"
