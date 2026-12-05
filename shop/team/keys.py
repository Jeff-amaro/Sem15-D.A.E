"""Team secret handling (task 5a): secrets come from the environment, never from code."""
import os

from django.core.exceptions import ImproperlyConfigured


def payment_key():
    """Return PAYMENT_API_KEY or fail with a clear message when it is unusable."""
    key = os.environ.get("PAYMENT_API_KEY", "").strip()
    if not key or key == "CHANGE-ME":
        raise ImproperlyConfigured(
            "PAYMENT_API_KEY is missing or still a placeholder. Define it as an environment "
            "variable (see .env.example for the name) before using the payment provider."
        )
    return key
