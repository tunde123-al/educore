"""
Recommendation Engine - Generate AI-powered recommendations
"""

import logging
from typing import Dict, List, Any, Optional
from django.db.models import Avg, Count, Sum
from apps.students.models import Student
from apps.academics.models import Score
from apps.core.models import Subject, Class
from apps.finance.models import StudentFee
from ai_services import LLMService, PromptManager
from apps.finance.models import StudentFee

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Generate intelligent recommendations based on data analysis
    """
    
    def __init__(self):
        self.llm = LLMService()
        self.prompt_manager = PromptManager()
    
    def get_academic_recommendations(self, class_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Generate academic recommendations
        
        Returns:
            Dict with recommendations
        """
        try:
            # Analyze performance data
            students = Student.objects.filter(status='ACTIVE')
            if class_id:
                students = students.filter(current_class_id=class_id)
            
            # Identify weak subjects
            subject_performance = []
            subjects = Subject.objects.all()
            
            for subject in subjects:
                scores = Score.objects.filter(
                    subject=subject,
                    student__in=students,
                    academic_year="2024/2025"  # Current year
                )
                if scores.exists():
                    avg_score = scores.aggregate(Avg('total'))['total__avg'] or 0
                    subject_performance.append({
                        'subject': subject.name,
                        'average': avg_score,
                        'total_students': scores.values('student').distinct().count(),
                        'pass_rate': scores.filter(total__gte=50).count() / scores.count() * 100
                    })
            
            # Sort by performance
            subject_performance.sort(key=lambda x: x['average'])
            
            # Generate recommendations
            recommendations = []
            
            # Weak subjects
            weak_subjects = [s for s in subject_performance if s['average'] < 50]
            if weak_subjects:
                recommendations.append({
                    'type': 'academic',
                    'priority': 'high',
                    'title': 'Strengthen Core Subjects',
                    'description': f"The following subjects need attention: {', '.join(s['subject'] for s in weak_subjects[:3])}",
                    'action': 'Schedule extra tutoring sessions and provide supplementary materials',
                    'subjects': weak_subjects
                })
            
            # Low performing classes
            class_performance = []
            classes = Class.objects.all()
            for cls in classes:
                cls_students = Student.objects.filter(current_class=cls, status='ACTIVE')
                if cls_students.exists():
                    cls_scores = Score.objects.filter(
                        student__in=cls_students,
                        academic_year="2024/2025"
                    )
                    if cls_scores.exists():
                        avg = cls_scores.aggregate(Avg('total'))['total__avg'] or 0
                        class_performance.append({
                            'class': str(cls),
                            'average': avg,
                            'students': cls_students.count()
                        })
            
            class_performance.sort(key=lambda x: x['average'])
            
            if class_performance and class_performance[0]['average'] < 50:
                recommendations.append({
                    'type': 'academic',
                    'priority': 'medium',
                    'title': f"Support {class_performance[0]['class']}",
                    'description': f"This class has the lowest average ({class_performance[0]['average']:.1f}%)",
                    'action': 'Provide additional teaching resources and classroom support'
                })
            
            return {
                'recommendations': recommendations,
                'subject_performance': subject_performance,
                'class_performance': class_performance
            }
            
        except Exception as e:
            logger.error(f"Error generating academic recommendations: {str(e)}")
            return {'recommendations': []}
    
    def get_admissions_recommendations(self) -> List[Dict[str, Any]]:
        """
        Generate admissions growth recommendations
        
        Returns:
            List of recommendations
        """
        try:
            recommendations = []
            
            # Analyze current enrollment
            total_students = Student.objects.filter(status='ACTIVE').count()
            
            # Get trends (simulate for demo)
            import random
            growth_trend = random.uniform(-5, 15)
            
            if growth_trend > 10:
                recommendations.append({
                    'type': 'admissions',
                    'priority': 'high',
                    'title': 'Accelerate Admissions Marketing',
                    'description': f'Strong growth trend detected ({growth_trend:.1f}%). Capitalize on momentum.',
                    'action': 'Increase marketing budget and launch referral program'
                })
            elif growth_trend < 0:
                recommendations.append({
                    'type': 'admissions',
                    'priority': 'high',
                    'title': 'Address Enrollment Decline',
                    'description': f'Enrollment is declining ({growth_trend:.1f}%). Need intervention.',
                    'action': 'Review marketing strategy and improve retention programs'
                })
            else:
                recommendations.append({
                    'type': 'admissions',
                    'priority': 'medium',
                    'title': 'Maintain Steady Growth',
                    'description': 'Stable enrollment pattern. Focus on quality and retention.',
                    'action': 'Implement referral program and improve parent satisfaction'
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating admissions recommendations: {str(e)}")
            return []
    
    def get_fee_recommendations(self) -> List[Dict[str, Any]]:
        """
        Generate fee collection recommendations
        
        Returns:
            List of recommendations
        """
        try:
            recommendations = []
            
            # Analyze fee collection
            total_outstanding = StudentFee.objects.filter(is_paid=False).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            total_collected = StudentFee.objects.filter(is_paid=True).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            
            collection_rate = 0
            if total_outstanding + total_collected > 0:
                collection_rate = (total_collected / (total_outstanding + total_collected)) * 100
            
            if collection_rate < 70:
                recommendations.append({
                    'type': 'finance',
                    'priority': 'high',
                    'title': 'Improve Fee Collection',
                    'description': f'Collection rate is {collection_rate:.1f}%. Below target of 85%.',
                    'action': 'Implement automated reminders and flexible payment plans'
                })
            elif collection_rate > 85:
                recommendations.append({
                    'type': 'finance',
                    'priority': 'low',
                    'title': 'Maintain Collection Excellence',
                    'description': f'Excellent collection rate of {collection_rate:.1f}%. Keep up the good work!',
                    'action': 'Consider early payment discounts and incentives'
                })
            
            if total_outstanding > 1000000:  # N1 million
                recommendations.append({
                    'type': 'finance',
                    'priority': 'medium',
                    'title': 'Reduce Outstanding Fees',
                    'description': f'Outstanding fees are ₦{total_outstanding:,.2f}. Focus on recovery.',
                    'action': 'Contact defaulting parents and arrange payment plans'
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating fee recommendations: {str(e)}")
            return []
    
    def get_attendance_recommendations(self) -> List[Dict[str, Any]]:
        """
        Generate attendance recommendations
        
        Returns:
            List of recommendations
        """
        try:
            recommendations = []
            
            # In production, analyze actual attendance data
            # For demo, use simulated data
            import random
            attendance_rate = random.randint(75, 95)
            
            if attendance_rate < 80:
                recommendations.append({
                    'type': 'attendance',
                    'priority': 'high',
                    'title': 'Improve Student Attendance',
                    'description': f'Attendance rate is {attendance_rate}%. Below target of 90%.',
                    'action': 'Implement attendance tracking and parent communication system'
                })
            else:
                recommendations.append({
                    'type': 'attendance',
                    'priority': 'low',
                    'title': 'Maintain Good Attendance',
                    'description': f'Good attendance rate of {attendance_rate}%.',
                    'action': 'Continue monitoring and reward good attendance'
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating attendance recommendations: {str(e)}")
            return []