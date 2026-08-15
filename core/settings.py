import os
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-your-secret-key')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = ['*']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_celery_results',
    'django_celery_beat',
    'django_filters',
    'drf_yasg',
    
    # Local apps
    'apps.core',
    'apps.students',
    'apps.academics',
    'apps.finance',
    'apps.ai',
    'apps.chatbot',
    'apps.analytics',
    'apps.attendance',
    'apps.communication',
    'apps.notifications',
    'apps.accounts',
    'apps.configuration', 
    'apps.administration',
    'apps.reports',
    'apps.knowledge',
    'apps.automation',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'core.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'apps.core.context_processors.education_settings',
                # Add custom processor for education settings
                'apps.core.context_processors.education_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'core.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': config('DB_NAME', default='educore_db'),
        'USER': config('DB_USER', default='postgres'),
        'PASSWORD': config('DB_PASSWORD', default='4321'),
        'HOST': config('DB_HOST', default='localhost'),
        'PORT': config('DB_PORT', default='5432'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'Africa/Lagos'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

LOGIN_URL = 'admin_panel:login'
LOGIN_REDIRECT_URL = 'dashboard'

AUTH_USER_MODEL = 'accounts.User'

# ============================================================
# EDUCATION SYSTEM SETTINGS (for multi‑country support)
# ============================================================

# Choose one: 'NIGERIA', 'UK', 'CANADA'
EDUCATION_SYSTEM = config('EDUCATION_SYSTEM', default='NIGERIA')

# Currency symbol mapping
CURRENCY_SYMBOLS = {
    'NIGERIA': '₦',
    'UK': '£',
    'CANADA': 'C$',
}
CURRENCY_SYMBOL = CURRENCY_SYMBOLS.get(EDUCATION_SYSTEM, '₦')

# Academic year separator (slash or dash)
ACADEMIC_YEAR_SEPARATOR = '/' if EDUCATION_SYSTEM == 'NIGERIA' else '-'

# Grading system configuration
GRADING_SYSTEMS = {
    'NIGERIA': {
        'scale': [
            (75, 'A1'), (70, 'B2'), (65, 'B3'), (60, 'C4'),
            (55, 'C5'), (50, 'C6'), (45, 'D7'), (40, 'E8'), (0, 'F9')
        ],
        'pass_mark': 40,
        'display': 'A1: 75-100 | B2: 70-74 | B3: 65-69 | C4: 60-64 | C5: 55-59 | C6: 50-54 | D7: 45-49 | E8: 40-44 | F9: 0-39'
    },
    'UK': {
        'scale': [
            (90, '9'), (80, '8'), (70, '7'), (60, '6'),
            (50, '5'), (40, '4'), (30, '3'), (20, '2'), (0, '1')
        ],
        'pass_mark': 40,
        'display': '9: 90-100 | 8: 80-89 | 7: 70-79 | 6: 60-69 | 5: 50-59 | 4: 40-49 | 3: 30-39 | 2: 20-29 | 1: 0-19'
    },
    'CANADA': {
        'scale': [
            (90, 'A+'), (85, 'A'), (80, 'A-'), (77, 'B+'),
            (73, 'B'), (70, 'B-'), (67, 'C+'), (63, 'C'),
            (60, 'C-'), (50, 'D'), (0, 'F')
        ],
        'pass_mark': 50,
        'display': 'A+: 90-100 | A: 85-89 | A-: 80-84 | B+: 77-79 | B: 73-76 | B-: 70-72 | C+: 67-69 | C: 63-66 | C-: 60-62 | D: 50-59 | F: 0-49'
    }
}

# Term names
TERM_NAMES = {
    'NIGERIA': ['First Term', 'Second Term', 'Third Term'],
    'UK': ['Autumn Term', 'Spring Term', 'Summer Term'],
    'CANADA': ['Semester 1', 'Semester 2', 'Summer Term'],
}