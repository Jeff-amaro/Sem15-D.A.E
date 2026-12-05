"""Team production settings (task 5b): HTTPS, cookies, hosts and key from the environment."""
from django.core.exceptions import ImproperlyConfigured


def production_settings(env):
    """Build and validate the production settings dictionary from ``env``."""
    key = env.get("DJANGO_SECRET_KEY", "")
    if len(key) < 32 or key.startswith("dev-"):
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY must come from the environment and have at least 32 characters."
        )

    hosts = [host.strip() for host in env.get("DJANGO_ALLOWED_HOSTS", "").split(",") if host.strip()]
    if not hosts or "*" in hosts:
        raise ImproperlyConfigured(
            "DJANGO_ALLOWED_HOSTS must list the real domains, without a wildcard."
        )

    return {
        "DEBUG": False,
        "SECRET_KEY": key,
        "ALLOWED_HOSTS": hosts,
        "SECURE_SSL_REDIRECT": True,
        "SECURE_PROXY_SSL_HEADER": ("HTTP_X_FORWARDED_PROTO", "https"),
        "SESSION_COOKIE_SECURE": True,
        "CSRF_COOKIE_SECURE": True,
        "SECURE_HSTS_SECONDS": 31536000,
        "SECURE_CONTENT_TYPE_NOSNIFF": True,
    }
