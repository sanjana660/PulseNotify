"""
Production settings for PulseNotify.
Used when deployed to production.
"""

from .base import *  # noqa
from decouple import config

DEBUG = False
ALLOWED_HOSTS = config('ALLOWED_HOSTS', 'example.com').split(',')

# Database - PostgreSQL for production
DATABASES = {
    'default': {
        'ENGINE': config('DB_ENGINE', 'django.db.backends.postgresql'),
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': config('DB_PORT', '5432'),
    }
}

# Security - strict for production
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_SECURITY_POLICY = {
    'default-src': ("'self'",),
    'script-src': ("'self'", "'unsafe-inline'"),
    'style-src': ("'self'", "'unsafe-inline'"),
}

# CORS
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS', 'https://example.com').split(',')
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS', 'https://example.com').split(',')

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/django/error.log',
        },
    },
    'root': {
        'handlers': ['file'],
        'level': 'ERROR',
    },
}
