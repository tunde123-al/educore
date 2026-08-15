"""
Performance Analysis Service - Analyze academic performance data
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from django.db.models import Avg, Count, Sum, Max, Min, Q
from django.db.models.functions import TruncMonth
from apps.students.models import Student
from apps.academics.models import Score
from apps.core.models import Subject, Class, AcademicYear
from apps.core.models import Class, AcademicYear, Term

logger = logging.getLogger(__name__)


class PerformanceAnalysisService:
    """
    Service for analyzing academic performance
    """
    
    def __init__(self):
        self.current_year = AcademicYear.objects.filter(is_current=True).first()
        self.current_term = Term.objects.filter(is_current=True).first()
    
    def get_class_performance_summary(self, class_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get performance summary for a class or all classes
        
        Returns:
            Dict with performance metrics
        """
        try:
            students = Student.objects.filter(status='ACTIVE')
            if class_id:
                students = students.filter(current_class_id=class_id)
            
            if not students.exists():
                return self._empty_performance_data()
            
            # Get all scores for these students
            scores = Score.objects.filter(
                student__in=students,
                academic_year=self.current_year.name if self.current_year else "2024/2025"
            )
            
            if not scores.exists():
                return self._empty_performance_data()
            
            # Calculate metrics
            total_students = students.count()
            
            # Average score per student
            avg_scores = scores.values('student').annotate(avg_score=Avg('total'))
            overall_avg = avg_scores.aggregate(Avg('avg_score'))['avg_score__avg'] or 0
            
            # Pass rate (score >= 50)
            passing_students = scores.values('student').filter(total__gte=50).distinct().count()
            pass_rate = (passing_students / total_students * 100) if total_students > 0 else 0
            
            # Best and worst performers
            student_scores = scores.values('student', 'student__first_name', 'student__last_name').annotate(
                total=Sum('total')
            ).order_by('-total')
            
            best_students = list(student_scores[:5])
            worst_students = list(student_scores.order_by('total')[:5])
            
            # Subject analysis
            subject_analysis = []
            subjects = Subject.objects.all()
            for subject in subjects:
                subject_scores = scores.filter(subject=subject)
                if subject_scores.exists():
                    subject_analysis.append({
                        'subject': subject.name,
                        'average': subject_scores.aggregate(Avg('total'))['total__avg'] or 0,
                        'highest': subject_scores.aggregate(Max('total'))['total__max'] or 0,
                        'lowest': subject_scores.aggregate(Min('total'))['total__min'] or 0,
                        'pass_rate': subject_scores.filter(total__gte=50).count() / subject_scores.count() * 100
                    })
            
            # Class ranking
            class_ranking = []
            classes = Class.objects.all()
            for cls in classes:
                cls_students = Student.objects.filter(current_class=cls, status='ACTIVE')
                if cls_students.exists():
                    cls_scores = Score.objects.filter(
                        student__in=cls_students,
                        academic_year=self.current_year.name if self.current_year else "2024/2025"
                    )
                    if cls_scores.exists():
                        avg = cls_scores.aggregate(Avg('total'))['total__avg'] or 0
                        class_ranking.append({
                            'class': str(cls),
                            'average': avg,
                            'student_count': cls_students.count()
                        })
            
            class_ranking.sort(key=lambda x: x['average'], reverse=True)
            
            return {
                'overall_average': round(overall_avg, 2),
                'pass_rate': round(pass_rate, 2),
                'total_students': total_students,
                'best_students': best_students,
                'worst_students': worst_students,
                'subject_analysis': subject_analysis,
                'class_ranking': class_ranking,
                'best_class': class_ranking[0] if class_ranking else None,
                'weakest_subject': min(subject_analysis, key=lambda x: x['average']) if subject_analysis else None,
            }
            
        except Exception as e:
            logger.error(f"Error in performance analysis: {str(e)}")
            return self._empty_performance_data()
    
    def _empty_performance_data(self) -> Dict[str, Any]:
        """Return empty performance data structure"""
        return {
            'overall_average': 0,
            'pass_rate': 0,
            'total_students': 0,
            'best_students': [],
            'worst_students': [],
            'subject_analysis': [],
            'class_ranking': [],
            'best_class': None,
            'weakest_subject': None,
        }
    
    def get_performance_trends(self, class_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Get performance trends over terms
        
        Returns:
            Dict with trend data
        """
        try:
            students = Student.objects.filter(status='ACTIVE')
            if class_id:
                students = students.filter(current_class_id=class_id)
            
            if not students.exists():
                return {'trends': []}
            
            # Get scores grouped by term
            trends = []
            academic_years = AcademicYear.objects.all().order_by('-name')[:3]
            
            for year in academic_years:
                for term in range(1, 4):
                    scores = Score.objects.filter(
                        student__in=students,
                        academic_year=year.name,
                        term=term
                    )
                    if scores.exists():
                        avg = scores.aggregate(Avg('total'))['total__avg'] or 0
                        trends.append({
                            'period': f"{year.name} T{term}",
                            'average': round(avg, 2),
                            'year': year.name,
                            'term': term
                        })
            
            return {
                'trends': trends,
                'current_average': trends[-1]['average'] if trends else 0,
                'improvement': (trends[-1]['average'] - trends[0]['average']) if len(trends) > 1 else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting performance trends: {str(e)}")
            return {'trends': []}
    
    def get_teacher_performance_summary(self) -> Dict[str, Any]:
        """
        Get teacher performance summary based on student results
        
        Returns:
            Dict with teacher performance metrics
        """
        try:
            # This is a simplified version - in production, you'd link teachers to subjects/classes
            subjects = Subject.objects.all()
            teacher_summary = []
            
            for subject in subjects:
                scores = Score.objects.filter(
                    subject=subject,
                    academic_year=self.current_year.name if self.current_year else "2024/2025"
                )
                if scores.exists():
                    avg_score = scores.aggregate(Avg('total'))['total__avg'] or 0
                    pass_count = scores.filter(total__gte=50).count()
                    total_count = scores.count()
                    
                    teacher_summary.append({
                        'subject': subject.name,
                        'average_score': round(avg_score, 2),
                        'pass_rate': round((pass_count / total_count * 100), 2) if total_count > 0 else 0,
                        'student_count': scores.values('student').distinct().count()
                    })
            
            teacher_summary.sort(key=lambda x: x['average_score'], reverse=True)
            
            return {
                'teacher_summary': teacher_summary,
                'best_performing': teacher_summary[0] if teacher_summary else None,
                'needs_improvement': teacher_summary[-1] if teacher_summary else None,
            }
            
        except Exception as e:
            logger.error(f"Error getting teacher summary: {str(e)}")
            return {'teacher_summary': []}
    
    def get_students_at_risk(self) -> List[Dict[str, Any]]:
        """
        Identify students at risk of academic failure
        
        Returns:
            List of at-risk students with details
        """
        try:
            at_risk_students = []
            
            # Get all active students
            students = Student.objects.filter(status='ACTIVE')
            
            for student in students:
                # Get recent scores
                scores = Score.objects.filter(
                    student=student,
                    academic_year=self.current_year.name if self.current_year else "2024/2025"
                )
                
                if scores.exists():
                    # Calculate average
                    avg_score = scores.aggregate(Avg('total'))['total__avg'] or 0
                    
                    # Check if at risk (average < 40 or failing multiple subjects)
                    failing_subjects = scores.filter(total__lt=40).count()
                    total_subjects = scores.count()
                    
                    if avg_score < 40 or failing_subjects > total_subjects * 0.5:
                        at_risk_students.append({
                            'student_id': student.id,
                            'student_name': student.full_name(),
                            'class': str(student.current_class),
                            'average_score': round(avg_score, 2),
                            'failing_subjects': failing_subjects,
                            'total_subjects': total_subjects,
                            'risk_level': 'High' if avg_score < 30 else 'Medium' if avg_score < 40 else 'Low',
                            'recommendation': self._get_recommendation(avg_score, failing_subjects, total_subjects)
                        })
            
            at_risk_students.sort(key=lambda x: x['average_score'])
            
            return at_risk_students
            
        except Exception as e:
            logger.error(f"Error identifying at-risk students: {str(e)}")
            return []
    
    def _get_recommendation(self, avg_score: float, failing: int, total: int) -> str:
        """Generate recommendation for at-risk student"""
        if avg_score < 30:
            return "Immediate intervention required. Schedule parent meeting and provide extra tutoring."
        elif avg_score < 40:
            if failing > total * 0.5:
                return "Academic support needed in multiple subjects. Create personalized learning plan."
            else:
                return "Focus on improving study habits and providing additional practice materials."
        else:
            return "Monitor progress closely. Consider peer tutoring or additional support."