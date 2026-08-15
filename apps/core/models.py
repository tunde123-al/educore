from django.db import models
from django.conf import settings

class School(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    logo = models.ImageField(upload_to='school_logos/', blank=True, null=True)
    
    class Meta:
        verbose_name_plural = "Schools"
    
    def __str__(self):
        return self.name

class AcademicYear(models.Model):
    name = models.CharField(max_length=20, unique=True)  # e.g., "2024/2025" or "2024-2025"
    is_current = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-name']
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if self.is_current:
            AcademicYear.objects.filter(is_current=True).update(is_current=False)
        super().save(*args, **kwargs)

class Term(models.Model):
    TERM_CHOICES = [
        (1, 'First Term'),
        (2, 'Second Term'),
        (3, 'Third Term'),
    ]
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='terms')
    term = models.IntegerField(choices=TERM_CHOICES)
    is_current = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['academic_year', 'term']
        ordering = ['academic_year', 'term']
    
    def __str__(self):
        return f"{self.academic_year} - {self.get_term_display()}"
    
    def save(self, *args, **kwargs):
        if self.is_current:
            Term.objects.filter(academic_year=self.academic_year, is_current=True).update(is_current=False)
        super().save(*args, **kwargs)

class Class(models.Model):
    # Combine class levels from all supported countries
    LEVEL_CHOICES = [
        # Nigeria
        ('JSS1', 'JSS 1'), ('JSS2', 'JSS 2'), ('JSS3', 'JSS 3'),
        ('SS1', 'SS 1'), ('SS2', 'SS 2'), ('SS3', 'SS 3'),
        # UK
        ('RECEPTION', 'Reception'),
        ('Y1', 'Year 1'), ('Y2', 'Year 2'), ('Y3', 'Year 3'),
        ('Y4', 'Year 4'), ('Y5', 'Year 5'), ('Y6', 'Year 6'),
        ('Y7', 'Year 7'), ('Y8', 'Year 8'), ('Y9', 'Year 9'),
        ('Y10', 'Year 10'), ('Y11', 'Year 11'), ('Y12', 'Year 12'),
        ('Y13', 'Year 13'),
        # Canada
        ('PK', 'Pre-Kindergarten'), ('K', 'Kindergarten'),
        ('G1', 'Grade 1'), ('G2', 'Grade 2'), ('G3', 'Grade 3'),
        ('G4', 'Grade 4'), ('G5', 'Grade 5'), ('G6', 'Grade 6'),
        ('G7', 'Grade 7'), ('G8', 'Grade 8'), ('G9', 'Grade 9'),
        ('G10', 'Grade 10'), ('G11', 'Grade 11'), ('G12', 'Grade 12'),
    ]
    
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='classes')
    name = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='classes')
    
    class Meta:
        unique_together = ['school', 'name', 'academic_year']
        ordering = ['name']
    
    def __str__(self):
        return f"{self.get_name_display()} - {self.academic_year}"

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"