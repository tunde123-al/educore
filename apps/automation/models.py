from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from apps.students.models import Student, Guardian
from apps.core.models import Class, AcademicYear, Term
from apps.finance.models import StudentFee

User = get_user_model()


class AutomationRule(models.Model):
    RULE_TYPES = [
        ('FEE_REMINDER', 'Fee Reminder'),
        ('ATTENDANCE_ALERT', 'Attendance Alert'),
        ('ACADEMIC_WARNING', 'Academic Warning'),
        ('PERFORMANCE_ALERT', 'Performance Alert'),
    ]
    
    name = models.CharField(max_length=200)
    rule_type = models.CharField(max_length=20, choices=RULE_TYPES)
    is_active = models.BooleanField(default=True)
    conditions = models.JSONField(default=dict)
    actions = models.JSONField(default=dict)
    frequency = models.CharField(max_length=50, default='daily')
    priority = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.get_rule_type_display()} - {self.name}"


class AutomatedMessage(models.Model):
    CHANNEL_CHOICES = [
        ('EMAIL', 'Email'),
        ('SMS', 'SMS'),
        ('WHATSAPP', 'WhatsApp'),
        ('IN_APP', 'In-App'),
        ('REPORT', 'Report'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SENT', 'Sent'),
        ('FAILED', 'Failed'),
        ('READ', 'Read'),
        ('SCHEDULED', 'Scheduled'),
    ]
    
    recipient_type = models.CharField(max_length=20)
    recipient = models.JSONField(default=list)
    subject = models.CharField(max_length=200)
    content = models.TextField()
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    metadata = models.JSONField(default=dict, blank=True)
    scheduled_for = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subject} - {self.get_channel_display()} - {self.get_status_display()}"


class AutomationJob(models.Model):
    JOB_TYPES = [
        ('FEE_REMINDER', 'Fee Reminder Job'),
        ('ATTENDANCE_REPORT', 'Attendance Report'),
        ('ACADEMIC_WARNING', 'Academic Warning'),
        ('WEEKLY_REPORT', 'Weekly Report'),
        ('MONTHLY_REPORT', 'Monthly Report'),
        ('PRINCIPAL_SUMMARY', 'Principal Summary'),
    ]
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('RUNNING', 'Running'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
    ]
    
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    results = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_job_type_display()} - {self.get_status_display()} - {self.created_at}"


class NotificationPreference(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notification_preferences')
    email_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)
    whatsapp_enabled = models.BooleanField(default=False)
    in_app_enabled = models.BooleanField(default=True)
    
    fee_reminders = models.BooleanField(default=True)
    attendance_alerts = models.BooleanField(default=True)
    academic_warnings = models.BooleanField(default=True)
    weekly_reports = models.BooleanField(default=True)
    monthly_reports = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - Notification Preferences"