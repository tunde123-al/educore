"""
Attendance Analysis Service - Analyze attendance patterns
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from django.db.models import Count, Avg, Q
from apps.students.models import Student

logger = logging.getLogger(__name__)


class AttendanceAnalysisService:
    """
    Service for analyzing attendance patterns
    """
    
    def __init__(self):
        # In a real implementation, this would use an Attendance model
        # For now, we'll simulate attendance data based on scores and patterns
        pass
    
    def get_attendance_trend(self) -> Dict[str, Any]:
        """
        Get attendance trends
        
        Returns:
            Dict with attendance metrics
        """
        try:
            # Simulate attendance data (in production, query actual Attendance model)
            # For demo purposes, generate realistic patterns
            import random
            
            months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            current_month = datetime.now().month
            
            # Generate attendance data for the last 12 months
            attendance_data = []
            for i in range(12):
                month_idx = (current_month - i - 1) % 12
                # Simulate attendance rate between 75-95%
                base_rate = 85
                variance = random.randint(-10, 10)
                rate = min(100, max(60, base_rate + variance))
                attendance_data.append({
                    'month': months[month_idx],
                    'rate': rate,
                    'total_days': 20,
                    'present_days': int(20 * rate / 100)
                })
            
            attendance_data.reverse()
            
            # Calculate overall attendance
            overall_avg = sum(d['rate'] for d in attendance_data) / len(attendance_data) if attendance_data else 0
            
            return {
                'attendance_data': attendance_data,
                'overall_average': round(overall_avg, 2),
                'current_month_rate': attendance_data[-1]['rate'] if attendance_data else 0,
                'trend': self._calculate_trend(attendance_data)
            }
            
        except Exception as e:
            logger.error(f"Error in attendance analysis: {str(e)}")
            return {
                'attendance_data': [],
                'overall_average': 0,
                'current_month_rate': 0,
                'trend': 'stable'
            }
    
    def _calculate_trend(self, data: List[Dict]) -> str:
        """Calculate attendance trend"""
        if len(data) < 3:
            return 'stable'
        
        rates = [d['rate'] for d in data[-3:]]
        if rates[-1] > rates[0] + 5:
            return 'improving'
        elif rates[-1] < rates[0] - 5:
            return 'declining'
        else:
            return 'stable'
    
    def get_class_attendance_comparison(self) -> List[Dict[str, Any]]:
        """
        Get attendance comparison between classes
        
        Returns:
            List of class attendance metrics
        """
        try:
            classes = []
            students_by_class = {}
            
            # Simulate attendance by class (in production, query actual data)
            import random
            
            all_classes = Student.objects.filter(status='ACTIVE').values_list('current_class', flat=True).distinct()
            
            for class_id in all_classes:
                if class_id:
                    student_count = Student.objects.filter(current_class_id=class_id, status='ACTIVE').count()
                    # Simulate attendance rate between 70-95%
                    rate = random.randint(70, 95)
                    classes.append({
                        'class': str(Student.objects.filter(current_class_id=class_id).first().current_class) if Student.objects.filter(current_class_id=class_id).exists() else f"Class {class_id}",
                        'attendance_rate': rate,
                        'student_count': student_count,
                        'below_80': rate < 80
                    })
            
            classes.sort(key=lambda x: x['attendance_rate'], reverse=True)
            
            return classes
            
        except Exception as e:
            logger.error(f"Error in class attendance comparison: {str(e)}")
            return []