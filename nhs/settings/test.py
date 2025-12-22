from .base import *  # noqa: F401, F403

DEBUG = False

# Use in-memory database for tests
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "nhs_test",
        "USER": "nhs",
        "PASSWORD": "nhs",
        "HOST": "db",
        "PORT": "5432",
    }
}

# Speed up password hashing in tests
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]

# Disable logging during tests
LOGGING = {}

# Email backend for tests
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
