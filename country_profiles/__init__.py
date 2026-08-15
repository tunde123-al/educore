from importlib import import_module
from django.conf import settings

PROFILE_MODULE = getattr(settings, 'COUNTRY_PROFILES_MODULE', 'country_profiles')

def get_profile(country_code):
    try:
        module = import_module(f"{PROFILE_MODULE}.{country_code.lower()}")
        return module.PROFILE
    except ImportError:
        raise ValueError(f"Country profile for '{country_code}' not found.")