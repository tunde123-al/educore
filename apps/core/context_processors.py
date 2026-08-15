from django.conf import settings

def education_settings(request):
    return {
        'education_system': getattr(settings, 'EDUCATION_SYSTEM', 'NIGERIA'),
        'currency_symbol': getattr(settings, 'CURRENCY_SYMBOL', '₦'),
        'academic_year_separator': getattr(settings, 'ACADEMIC_YEAR_SEPARATOR', '/'),
        'grading_display': settings.GRADING_SYSTEMS.get(
            getattr(settings, 'EDUCATION_SYSTEM', 'NIGERIA'), {}
        ).get('display', ''),
    }