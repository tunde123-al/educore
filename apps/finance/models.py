from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from django.conf import settings
from apps.core.models import School, Class
from apps.students.models import Student


class Fee(models.Model):
    FEE_TYPE_CHOICES = [
        ('TUITION', 'Tuition'),
        ('PTA', 'PTA Levy'),
        ('EXAM', 'Exam Fee'),
        ('SPORTS', 'Sports'),
        ('LIBRARY', 'Library'),
        ('LAB', 'Laboratory'),
        ('OTHER', 'Other'),
    ]
    
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='fees')
    name = models.CharField(max_length=100)
    fee_type = models.CharField(max_length=10, choices=FEE_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    academic_year = models.CharField(max_length=9)
    term = models.IntegerField(choices=[(1, 'First Term'), (2, 'Second Term'), (3, 'Third Term')])
    due_date = models.DateField()
    
    class Meta:
        unique_together = ['school', 'name', 'academic_year', 'term']
    
    def __str__(self):
        currency = getattr(settings, 'CURRENCY_SYMBOL', '₦')
        return f"{self.name} - {currency}{self.amount} ({self.academic_year} T{self.term})"


class FeeAssignment(models.Model):
    ASSIGNMENT_CHOICES = [
        ('ALL', 'All Students'),
        ('CLASS', 'Specific Class'),
        ('LEVEL', 'Class Level'),
    ]
    
    fee = models.ForeignKey(Fee, on_delete=models.CASCADE, related_name='assignments')
    assignment_type = models.CharField(max_length=10, choices=ASSIGNMENT_CHOICES)
    target_class = models.ForeignKey(Class, on_delete=models.CASCADE, null=True, blank=True)
    target_level = models.CharField(max_length=10, blank=True, help_text="e.g., JSS1, SS2")
    
    def __str__(self):
        if self.assignment_type == 'ALL':
            return f"{self.fee.name} - All Students"
        elif self.assignment_type == 'CLASS':
            return f"{self.fee.name} - {self.target_class}"
        else:
            return f"{self.fee.name} - {self.target_level}"


class StudentFee(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fees')
    fee = models.ForeignKey(Fee, on_delete=models.CASCADE)
    amount_owed = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    is_paid = models.BooleanField(default=False)
    paid_date = models.DateField(null=True, blank=True)
    
    class Meta:
        unique_together = ['student', 'fee']
        ordering = ['due_date']
    
    def __str__(self):
        currency = getattr(settings, 'CURRENCY_SYMBOL', '₦')
        return f"{self.student} - {self.fee.name} - {currency}{self.amount_owed}"


class FeePayment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('TRANSFER', 'Bank Transfer'),
        ('POS', 'POS'),
        ('CHEQUE', 'Cheque'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='payments')
    student_fee = models.ForeignKey(StudentFee, on_delete=models.CASCADE, related_name='payments', null=True, blank=True)
    fee = models.ForeignKey(Fee, on_delete=models.CASCADE, related_name='payments', null=True, blank=True)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD_CHOICES)
    transaction_reference = models.CharField(max_length=100, unique=True)
    receipt_number = models.CharField(max_length=50, unique=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-payment_date']
    
    def save(self, *args, **kwargs):
        if not self.receipt_number:
            import random
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = str(random.randint(1000, 9999))
            self.receipt_number = f"RCP{date_str}{random_str}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        currency = getattr(settings, 'CURRENCY_SYMBOL', '₦')
        return f"{self.receipt_number} - {self.student} - {currency}{self.amount_paid}"