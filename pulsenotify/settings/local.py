"""
Local development settings for PulseNotify.
Used locally during development.
"""

from .base import *  # noqa
from decouple import config

DEBUG = True
ALLOWED_HOSTS = config('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Database - SQLite for local development (PostgreSQL option commented below)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': 'db.sqlite3',
    }
}

# PostgreSQL alternative (uncomment to use with docker-compose)
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': config('DB_NAME', 'pulsenotify'),
#         'USER': config('DB_USER', 'pulsenotify'),
#         'PASSWORD': config('DB_PASSWORD', 'pulsenotify123'),
#         'HOST': config('DB_HOST', 'localhost'),
#         'PORT': config('DB_PORT', '5432'),
#     }
# }

# CORS and Security - lenient for development
CSRF_TRUSTED_ORIGINS = ['http://localhost:3000', 'http://localhost:8000']
CORS_ALLOWED_ORIGINS = ['http://localhost:3000', 'http://localhost:8000']

# Logging
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'DEBUG',
    },
}
