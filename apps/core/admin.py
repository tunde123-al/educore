from django.contrib import admin
from .models import School, AcademicYear, Term, Class, Subject

admin.site.site_header = 'EduCore Admin'
admin.site.site_title = 'EduCore Admin'
admin.site.index_title = 'Welcome to EduCore Administration'
admin.site.index_template = 'admin/custom_index.html'

@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ['name', 'phone', 'email']

@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_current']

@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ['academic_year', 'term', 'is_current']

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ['name', 'school', 'academic_year']
    list_filter = ['school', 'academic_year']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']