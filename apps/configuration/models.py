from django.db import models
from django.core.validators import MinValueValidator

class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=2, unique=True)  # ISO 3166-1 alpha-2
    flag = models.ImageField(upload_to='flags/', blank=True, null=True)
    default_language = models.CharField(max_length=10, default='en')
    default_timezone = models.CharField(max_length=50, default='Africa/Lagos')
    default_currency = models.ForeignKey('Currency', on_delete=models.SET_NULL, null=True, related_name='+')

    def __str__(self):
        return self.name

class ProvinceState(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='provinces')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10)
    # Additional region-specific info could be stored here

    class Meta:
        unique_together = ['country', 'code']

    def __str__(self):
        return f"{self.name}, {self.country.name}"

class EducationSystem(models.Model):
    name = models.CharField(max_length=100, unique=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='education_systems')
    # e.g., "WAEC", "GCSE", "Provincial"

    def __str__(self):
        return self.name

class AcademicCalendar(models.Model):
    education_system = models.ForeignKey(EducationSystem, on_delete=models.CASCADE, related_name='calendars')
    name = models.CharField(max_length=100)  # e.g., "3 Terms", "Semesters"
    term_names = models.JSONField(default=list)  # e.g., ['First Term', 'Second Term', 'Third Term']

    def __str__(self):
        return f"{self.name} ({self.education_system.name})"

class Currency(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=3, unique=True)  # ISO 4217
    symbol = models.CharField(max_length=5)
    decimal_places = models.IntegerField(default=2)

    def __str__(self):
        return f"{self.code} ({self.symbol})"

class GradingScheme(models.Model):
    education_system = models.ForeignKey(EducationSystem, on_delete=models.CASCADE, related_name='grading_schemes')
    name = models.CharField(max_length=100)
    scale = models.JSONField()  # e.g., [{"min": 75, "grade": "A1"}, ...]
    pass_mark = models.IntegerField(default=40)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.education_system.name})"

class SchoolLevel(models.Model):
    education_system = models.ForeignKey(EducationSystem, on_delete=models.CASCADE, related_name='levels')
    name = models.CharField(max_length=50)  # "Primary", "JSS", "Year 1"
    code = models.CharField(max_length=10, blank=True)
    order = models.IntegerField()
    next_level = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.name} ({self.education_system.name})"

class ExamSystem(models.Model):
    education_system = models.ForeignKey(EducationSystem, on_delete=models.CASCADE, related_name='exam_systems')
    name = models.CharField(max_length=100)  # "WAEC", "NECO", "GCSE", "Provincial Assessment"

    def __str__(self):
        return self.name

class PaymentProvider(models.Model):
    country = models.ForeignKey(Country, on_delete=models.CASCADE, related_name='payment_providers')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=30)  # e.g., "paystack", "flutterwave"
    is_active = models.BooleanField(default=True)
    config = models.JSONField(default=dict)

    def __str__(self):
        return self.name

# Additional models: DateFormat, NumberFormat, Language can be simpler with settings.
# We'll include them in the country profile instead of separate models.