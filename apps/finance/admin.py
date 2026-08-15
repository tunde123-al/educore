from django.contrib import admin
from .models import Fee, FeeAssignment, StudentFee

@admin.register(Fee)
class FeeAdmin(admin.ModelAdmin):
    list_display = ['name', 'fee_type', 'amount', 'academic_year', 'term', 'due_date']
    list_filter = ['school', 'fee_type', 'academic_year', 'term']

@admin.register(FeeAssignment)
class FeeAssignmentAdmin(admin.ModelAdmin):
    list_display = ['fee', 'assignment_type', 'target_class', 'target_level']

@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):
    list_display = ['student', 'fee', 'amount_owed', 'due_date', 'is_paid']
    list_filter = ['is_paid', 'due_date']
    search_fields = ['student__first_name', 'student__last_name']