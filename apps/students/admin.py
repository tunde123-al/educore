from django.contrib import admin
from .models import Student, Guardian

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['admission_number', 'last_name', 'first_name', 'current_class', 'guardian', 'status']
    list_filter = ['school', 'current_class', 'status']
    search_fields = ['admission_number', 'first_name', 'last_name']

@admin.register(Guardian)
class GuardianAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'phone', 'email', 'relationship']
    search_fields = ['first_name', 'last_name', 'email', 'phone']