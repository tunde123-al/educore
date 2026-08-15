"""
Automation Engine - Core automation logic
"""

import logging
import json
from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from apps.students.models import Student, Guardian
from apps.academics.models import Score
from apps.finance.models import StudentFee
from apps.core.models import Class, AcademicYear, Term
from apps.automation.models import AutomatedMessage, AutomationJob, NotificationPreference
from apps.automation.services.notification_service import NotificationService

logger = logging.getLogger(__name__)


class AutomationEngine:
    """
    Core automation engine that evaluates rules and triggers actions
    """
    
    def __init__(self):
        self.current_year = AcademicYear.objects.filter(is_current=True).first()
        self.current_term = Term.objects.filter(is_current=True).first()
        self.notification_service = NotificationService()
    
    def run_fee_reminders(self) -> Dict[str, Any]:
        """
        Check and send fee reminders
        """
        results = {
            'processed': 0,
            'sent': 0,
            'failed': 0,
            'details': []
        }
        
        try:
            # Get students with outstanding fees
            due_fees = StudentFee.objects.filter(
                is_paid=False,
                due_date__lte=date.today() + timedelta(days=7)
            ).select_related('student', 'student__guardian', 'fee')
            
            # Group by student
            student_fees = {}
            for fee in due_fees:
                student_id = fee.student.id
                if student_id not in student_fees:
                    student_fees[student_id] = {
                        'student': fee.student,
                        'fees': [],
                        'total': 0
                    }
                student_fees[student_id]['fees'].append(fee)
                student_fees[student_id]['total'] += fee.amount_owed
            
            # Send reminders
            for student_id, data in student_fees.items():
                student = data['student']
                guardian = student.guardian
                
                if not guardian:
                    continue
                
                results['processed'] += 1
                
                # Build message
                subject = f"Fee Reminder: {student.full_name()}"
                content = f"""
Dear {guardian.full_name()},

This is a reminder that the following fees are outstanding for {student.full_name()}:

{self._format_fee_list(data['fees'])}

Total Outstanding: ₦{data['total']:,.2f}
Due Date: {data['fees'][0].due_date.strftime('%d %b %Y')}

Please make payment at your earliest convenience.

Regards,
{student.school.name}
"""
                
                # Send notification
                success = self.notification_service.send_notification(
                    recipient=[guardian.email],
                    subject=subject,
                    content=content,
                    channel='EMAIL'
                )
                
                if success:
                    results['sent'] += 1
                    results['details'].append({
                        'student': student.full_name(),
                        'guardian': guardian.full_name(),
                        'status': 'sent'
                    })
                else:
                    results['failed'] += 1
            
            # Log the job
            AutomationJob.objects.create(
                job_type='FEE_REMINDER',
                status='COMPLETED',
                results=results
            )
            
        except Exception as e:
            logger.error(f"Error in fee reminders: {str(e)}")
            AutomationJob.objects.create(
                job_type='FEE_REMINDER',
                status='FAILED',
                error_message=str(e)
            )
        
        return results
    
    def run_academic_warnings(self) -> Dict[str, Any]:
        """
        Check and send academic warnings for struggling students
        """
        results = {
            'processed': 0,
            'sent': 0,
            'failed': 0,
            'details': []
        }
        
        try:
            # Get students with poor performance
            year = self.current_year.name if self.current_year else "2024/2025"
            
            # Find at-risk students
            at_risk_students = []
            students = Student.objects.filter(status='ACTIVE')
            
            for student in students:
                scores = Score.objects.filter(
                    student=student,
                    academic_year=year
                )
                
                if scores.exists():
                    avg_score = scores.aggregate(Avg('total'))['total__avg'] or 0
                    failing_subjects = scores.filter(total__lt=40).count()
                    total_subjects = scores.count()
                    
                    if avg_score < 45 or (failing_subjects > 0 and failing_subjects >= total_subjects * 0.5):
                        at_risk_students.append({
                            'student': student,
                            'avg_score': avg_score,
                            'failing_subjects': failing_subjects,
                            'total_subjects': total_subjects,
                            'scores': scores
                        })
            
            # Send warnings
            for data in at_risk_students:
                student = data['student']
                guardian = student.guardian
                
                if not guardian:
                    continue
                
                results['processed'] += 1
                
                # Build warning message
                subject = f"Academic Warning: {student.full_name()}"
                content = f"""
Dear {guardian.full_name()},

We want to draw your attention to {student.first_name}'s academic performance.

Current Performance Summary:
- Average Score: {data['avg_score']:.1f}%
- Failing Subjects: {data['failing_subjects']} out of {data['total_subjects']}
- Overall Status: Needs Improvement

Please note:
1. Additional support is recommended
2. Please discuss with your child about study habits
3. Contact the school for extra tutoring options

We are here to support {student.first_name}'s academic success.

Regards,
{student.school.name}
"""
                
                success = self.notification_service.send_notification(
                    recipient=[guardian.email],
                    subject=subject,
                    content=content,
                    channel='EMAIL'
                )
                
                if success:
                    results['sent'] += 1
                    results['details'].append({
                        'student': student.full_name(),
                        'guardian': guardian.full_name(),
                        'avg_score': data['avg_score'],
                        'status': 'sent'
                    })
                else:
                    results['failed'] += 1
            
            # Log the job
            AutomationJob.objects.create(
                job_type='ACADEMIC_WARNING',
                status='COMPLETED',
                results=results
            )
            
        except Exception as e:
            logger.error(f"Error in academic warnings: {str(e)}")
            AutomationJob.objects.create(
                job_type='ACADEMIC_WARNING',
                status='FAILED',
                error_message=str(e)
            )
        
        return results
    
    def generate_weekly_report(self) -> Dict[str, Any]:
        """
        Generate weekly report
        """
        try:
            # Calculate weekly metrics
            week_start = datetime.now() - timedelta(days=7)
            
            # New enrollments
            new_students = Student.objects.filter(
                enrollment_date__gte=week_start
            ).count()
            
            # Fee collection
            week_fees = StudentFee.objects.filter(
                is_paid=True,
                paid_date__gte=week_start
            )
            week_collected = week_fees.aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            
            # Attendance (simplified - in production use actual attendance model)
            attendance_rate = 0  # Placeholder
            
            # Performance (simplified)
            year = self.current_year.name if self.current_year else "2024/2025"
            week_scores = Score.objects.filter(
                academic_year=year,
                created_at__gte=week_start
            )
            week_avg = week_scores.aggregate(Avg('total'))['total__avg'] or 0
            
            # Generate report
            report_content = f"""
WEEKLY REPORT - {datetime.now().strftime('%d %b %Y')}

Key Metrics:
- New Enrollments: {new_students}
- Fees Collected: ₦{week_collected:,.2f}
- Average Score: {week_avg:.1f}%
- Attendance Rate: {attendance_rate}%

Weekly Summary:
This week, the school saw {new_students} new enrollments and collected ₦{week_collected:,.2f} in fees.
The academic performance is at {week_avg:.1f}% average.

Actions Required:
1. Continue monitoring student performance
2. Follow up on outstanding fees
3. Maintain good attendance practices

Generated: {datetime.now().strftime('%d %b %Y %H:%M')}
"""
            
            # Send to admin
            admins = User.objects.filter(is_staff=True)
            for admin in admins:
                if admin.email:
                    self.notification_service.send_notification(
                        recipient=[admin.email],
                        subject=f"Weekly Report - {datetime.now().strftime('%d %b %Y')}",
                        content=report_content,
                        channel='EMAIL'
                    )
            
            # Log the job
            AutomationJob.objects.create(
                job_type='WEEKLY_REPORT',
                status='COMPLETED',
                results={
                    'new_students': new_students,
                    'week_collected': week_collected,
                    'week_avg': week_avg,
                    'report': report_content
                }
            )
            
            return {
                'success': True,
                'new_students': new_students,
                'week_collected': week_collected,
                'week_avg': week_avg
            }
            
        except Exception as e:
            logger.error(f"Error in weekly report: {str(e)}")
            AutomationJob.objects.create(
                job_type='WEEKLY_REPORT',
                status='FAILED',
                error_message=str(e)
            )
            return {'success': False, 'error': str(e)}
    
    def generate_monthly_report(self) -> Dict[str, Any]:
        """
        Generate monthly report
        """
        try:
            month_start = datetime.now() - timedelta(days=30)
            
            # Monthly metrics
            new_students = Student.objects.filter(
                enrollment_date__gte=month_start
            ).count()
            
            month_fees = StudentFee.objects.filter(
                is_paid=True,
                paid_date__gte=month_start
            )
            month_collected = month_fees.aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            
            total_students = Student.objects.filter(status='ACTIVE').count()
            total_outstanding = StudentFee.objects.filter(is_paid=False).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            
            # Performance
            year = self.current_year.name if self.current_year else "2024/2025"
            month_scores = Score.objects.filter(
                academic_year=year,
                created_at__gte=month_start
            )
            month_avg = month_scores.aggregate(Avg('total'))['total__avg'] or 0
            
            # Generate comprehensive report
            report_content = f"""
MONTHLY REPORT - {datetime.now().strftime('%B %Y')}

Executive Summary:
====================
Total Students: {total_students}
New Enrollments: {new_students}
Fees Collected: ₦{month_collected:,.2f}
Outstanding Fees: ₦{total_outstanding:,.2f}
Average Score: {month_avg:.1f}%

Detailed Analysis:
==================
1. Enrollment:
   - Total Active Students: {total_students}
   - New Students: {new_students}
   - Growth Rate: {(new_students / total_students * 100) if total_students > 0 else 0:.1f}%

2. Financial:
   - Fees Collected: ₦{month_collected:,.2f}
   - Outstanding Fees: ₦{total_outstanding:,.2f}
   - Collection Rate: {(month_collected / (month_collected + total_outstanding) * 100) if (month_collected + total_outstanding) > 0 else 0:.1f}%

3. Academic:
   - Average Score: {month_avg:.1f}%
   - Performance Trend: {self._get_performance_trend()}

Recommendations:
================
1. Continue focusing on academic improvement
2. Follow up on outstanding fees
3. Maintain enrollment growth strategies
4. Monitor student progress closely

Report Generated: {datetime.now().strftime('%d %b %Y %H:%M')}
"""
            
            # Send to principal/admin
            admins = User.objects.filter(is_staff=True)
            for admin in admins:
                if admin.email:
                    self.notification_service.send_notification(
                        recipient=[admin.email],
                        subject=f"Monthly Report - {datetime.now().strftime('%B %Y')}",
                        content=report_content,
                        channel='EMAIL'
                    )
            
            # Log the job
            AutomationJob.objects.create(
                job_type='MONTHLY_REPORT',
                status='COMPLETED',
                results={
                    'new_students': new_students,
                    'month_collected': month_collected,
                    'total_outstanding': total_outstanding,
                    'month_avg': month_avg,
                    'report': report_content
                }
            )
            
            return {
                'success': True,
                'new_students': new_students,
                'month_collected': month_collected,
                'total_outstanding': total_outstanding,
                'month_avg': month_avg
            }
            
        except Exception as e:
            logger.error(f"Error in monthly report: {str(e)}")
            AutomationJob.objects.create(
                job_type='MONTHLY_REPORT',
                status='FAILED',
                error_message=str(e)
            )
            return {'success': False, 'error': str(e)}
    
    def generate_principal_summary(self) -> Dict[str, Any]:
        """
        Generate summary for principal
        """
        try:
            total_students = Student.objects.filter(status='ACTIVE').count()
            total_fees = StudentFee.objects.filter(is_paid=True).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            total_outstanding = StudentFee.objects.filter(is_paid=False).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            
            # Performance metrics
            year = self.current_year.name if self.current_year else "2024/2025"
            all_scores = Score.objects.filter(academic_year=year)
            overall_avg = all_scores.aggregate(Avg('total'))['total__avg'] or 0
            pass_rate = all_scores.filter(total__gte=50).count() / all_scores.count() * 100 if all_scores.count() > 0 else 0
            
            # Class ranking
            class_ranking = []
            classes = Class.objects.all()
            for cls in classes:
                cls_scores = Score.objects.filter(
                    school_class=cls,
                    academic_year=year
                )
                if cls_scores.exists():
                    avg = cls_scores.aggregate(Avg('total'))['total__avg'] or 0
                    class_ranking.append({
                        'class': cls.name,
                        'average': avg,
                        'students': Student.objects.filter(current_class=cls).count()
                    })
            
            class_ranking.sort(key=lambda x: x['average'], reverse=True)
            
            # At-risk students
            at_risk = []
            students = Student.objects.filter(status='ACTIVE')
            for student in students:
                scores = Score.objects.filter(student=student, academic_year=year)
                if scores.exists():
                    avg = scores.aggregate(Avg('total'))['total__avg'] or 0
                    if avg < 45:
                        at_risk.append({
                            'student': student.full_name(),
                            'average': avg
                        })
            
            # Generate summary
            summary_content = f"""
PRINCIPAL'S SUMMARY - {datetime.now().strftime('%d %b %Y')}

EXECUTIVE OVERVIEW
==================
Total Students: {total_students}
Total Fees Collected: ₦{total_fees:,.2f}
Outstanding Fees: ₦{total_outstanding:,.2f}
Overall Average Score: {overall_avg:.1f}%
Pass Rate: {pass_rate:.1f}%

CLASS PERFORMANCE RANKING
========================
{self._format_class_ranking(class_ranking)}

AT-RISK STUDENTS
================
{self._format_at_risk(at_risk)}

KEY INSIGHTS
============
1. Top Performing Class: {class_ranking[0]['class'] if class_ranking else 'N/A'}
2. Students Needing Support: {len(at_risk)}
3. Fee Collection Status: {'Good' if total_outstanding / (total_fees + total_outstanding) < 0.2 else 'Needs Attention'}

Recommendations:
1. Review performance of at-risk students
2. Enhance fee collection strategies
3. Celebrate top-performing classes

Generated: {datetime.now().strftime('%d %b %Y %H:%M')}
"""
            
            # Send to principal
            principal = User.objects.filter(is_staff=True, is_superuser=True).first()
            if principal and principal.email:
                self.notification_service.send_notification(
                    recipient=[principal.email],
                    subject=f"Principal Summary - {datetime.now().strftime('%d %b %Y')}",
                    content=summary_content,
                    channel='EMAIL'
                )
            
            return {
                'success': True,
                'total_students': total_students,
                'total_fees': total_fees,
                'overall_avg': overall_avg,
                'pass_rate': pass_rate,
                'at_risk_count': len(at_risk)
            }
            
        except Exception as e:
            logger.error(f"Error in principal summary: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def _format_fee_list(self, fees: List) -> str:
        """Format fee list for messages"""
        return "\n".join([f"• {fee.fee.name}: ₦{fee.amount_owed:,.2f} (Due: {fee.due_date.strftime('%d %b %Y')})" for fee in fees])
    
    def _format_class_ranking(self, ranking: List) -> str:
        """Format class ranking for reports"""
        return "\n".join([f"{i+1}. {r['class']}: {r['average']:.1f}% ({r['students']} students)" for i, r in enumerate(ranking)])
    
    def _format_at_risk(self, at_risk: List) -> str:
        """Format at-risk students for reports"""
        if not at_risk:
            return "No at-risk students identified."
        return "\n".join([f"• {s['student']}: {s['average']:.1f}%" for s in at_risk[:10]])
    
    def _get_performance_trend(self) -> str:
        """Calculate performance trend"""
        # Simplified - compare current term with previous term
        return "Improving"  # Placeholder