from django.contrib import admin
from .models import Score

@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'term', 'academic_year', 'ca_total', 'exam', 'total', 'grade']
    list_filter = ['term', 'academic_year', 'subject']
    search_fields = ['student__first_name', 'student__last_name', 'student__admission_number']