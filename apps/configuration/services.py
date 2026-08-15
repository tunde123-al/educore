from django.core.cache import cache
from django.apps import apps
from country_profiles import get_profile
from .models import Country, ProvinceState, EducationSystem, Currency, SchoolLevel

class ConfigurationService:
    def __init__(self, school):
        self.school = school
        self._profile = None
        self._load_profile()

    def _load_profile(self):
        if not self.school.country:
            # Fallback to Nigeria
            country_code = 'NG'
        else:
            country_code = self.school.country.code
        cache_key = f'country_profile_{country_code}'
        self._profile = cache.get(cache_key)
        if not self._profile:
            self._profile = get_profile(country_code)
            cache.set(cache_key, self._profile, 3600 * 24)

    def get_currency_symbol(self):
        return self._profile['currency']['symbol']

    def get_grading_scheme(self):
        return self._profile['education_system']['grading_scheme']

    def get_school_levels(self):
        return self._profile['school_levels']

    def get_default_subjects(self):
        return self._profile['default_subjects']

    def get_dashboard_widgets(self):
        return self._profile['dashboard_widgets']

    def get_menu_items(self):
        return self._profile['menu_items']

    def get_ai_prompt(self, key):
        return self._profile['ai_prompts'].get(key)

    # More convenience methods...