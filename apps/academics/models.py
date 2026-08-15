from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.conf import settings
from apps.core.models import Class, Subject
from apps.students.models import Student


class Score(models.Model):
    TERM_CHOICES = [
        (1, 'First Term'),
        (2, 'Second Term'),
        (3, 'Third Term'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='scores')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='scores')
    school_class = models.ForeignKey(Class, on_delete=models.CASCADE)
    term = models.IntegerField(choices=TERM_CHOICES)
    academic_year = models.CharField(max_length=9)
    
    # CA = 40 marks max (kept consistent, but you could adjust for UK/Canada)
    ca_test1 = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(20)], default=0)
    ca_test2 = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(15)], default=0)
    assignment = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(5)], default=0)
    
    # Exam = 60 marks max
    exam = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(60)], default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'subject', 'term', 'academic_year']

    def clean(self):
        ca_total = self.ca_test1 + self.ca_test2 + self.assignment
        if ca_total > 40:
            raise ValidationError(f'CA total cannot exceed 40. Current: {ca_total}')

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def ca_total(self):
        return self.ca_test1 + self.ca_test2 + self.assignment

    @property
    def total(self):
        return self.ca_total + self.exam

    @property
    def grade(self):
        """Return grade based on the current education system."""
        total = self.total
        system = getattr(settings, 'EDUCATION_SYSTEM', 'NIGERIA')
        grading = settings.GRADING_SYSTEMS.get(system, settings.GRADING_SYSTEMS['NIGERIA'])
        for threshold, grade in grading['scale']:
            if total >= threshold:
                return grade
        return 'F'  # fallback

    def __str__(self):
        return f"{self.student} - {self.subject} - {self.total}"