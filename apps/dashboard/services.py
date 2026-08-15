from apps.configuration.services import ConfigurationService
from apps.students.models import Student
from apps.finance.models import StudentFee
from django.db.models import Sum, Count

class DashboardWidgetService:
    def __init__(self, school):
        self.school = school
        self.config = ConfigurationService(school)

    def get_widgets(self):
        widgets = []
        for widget_def in self.config.get_dashboard_widgets():
            handler = getattr(self, f'_widget_{widget_def["id"]}', None)
            if handler:
                data = handler()
                widgets.append({
                    'id': widget_def['id'],
                    'title': widget_def['title'],
                    'type': widget_def['type'],
                    'value': data.get('value'),
                    'extra': data.get('extra'),
                })
        return widgets

    def _widget_total_students(self):
        count = Student.objects.filter(school=self.school, status='ACTIVE').count()
        return {'value': count}

    def _widget_revenue(self):
        total = StudentFee.objects.filter(student__school=self.school, is_paid=True).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
        return {'value': total}

    # ... implement all widgets