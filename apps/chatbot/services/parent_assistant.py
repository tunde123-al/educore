"""
Parent AI Assistant Service - Answers parent queries using school data
"""

import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from django.db.models import Sum, Count, Avg, Q
from apps.students.models import Student, Guardian
from apps.academics.models import Score, Subject
from apps.finance.models import StudentFee, Fee
from apps.core.models import Class, AcademicYear, Term
from ai_services import LLMService, PromptManager

logger = logging.getLogger(__name__)


class ParentAssistant:
    """
    AI Assistant for parents to inquire about their children
    """
    
    def __init__(self, guardian: Guardian, student: Student):
        self.guardian = guardian
        self.student = student
        self.current_year = AcademicYear.objects.filter(is_current=True).first()
        self.current_term = Term.objects.filter(is_current=True).first()
        self.llm = LLMService()
        self.prompt_manager = PromptManager()
    
    def process_query(self, question: str) -> Dict[str, Any]:
        """
        Process a parent's question and generate response from data
        """
        question_lower = question.lower()
        
        # Classify the question type
        query_type = self._classify_query(question_lower)
        
        # Get data based on query type
        if query_type == 'performance':
            response_data = self._get_performance_data()
        elif query_type == 'attendance':
            response_data = self._get_attendance_data()
        elif query_type == 'fees':
            response_data = self._get_fee_data()
        elif query_type == 'exams':
            response_data = self._get_exam_data()
        elif query_type == 'homework':
            response_data = self._get_homework_data()
        elif query_type == 'summary':
            response_data = self._get_summary_data()
        else:
            response_data = self._get_general_data(question)
        
        # Generate friendly response
        response = self._generate_response(question, query_type, response_data)
        
        # Log the query
        self._log_query(question, response, query_type)
        
        return {
            'success': True,
            'response': response,
            'data': response_data,
            'query_type': query_type
        }
    
    def _classify_query(self, question: str) -> str:
        """Classify the parent's question"""
        # Performance related
        if any(word in question for word in ['perform', 'score', 'grade', 'result', 'mark', 'average']):
            return 'performance'
        
        # Attendance related
        if any(word in question for word in ['attend', 'present', 'absent', 'school', 'come', 'class']):
            return 'attendance'
        
        # Fee related
        if any(word in question for word in ['fee', 'pay', 'money', 'owe', 'balance', 'cost', 'tuition']):
            return 'fees'
        
        # Exam related
        if any(word in question for word in ['exam', 'test', 'examination', 'assessment', 'quiz']):
            return 'exams'
        
        # Homework related
        if any(word in question for word in ['homework', 'assignment', 'project', 'take home']):
            return 'homework'
        
        # Summary/General
        if any(word in question for word in ['how', 'what', 'tell', 'about', 'child', 'ward']):
            return 'summary'
        
        return 'general'
    
    def _get_performance_data(self) -> Dict[str, Any]:
        """Get student performance data"""
        try:
            # Get scores for current term
            scores = Score.objects.filter(
                student=self.student,
                academic_year=self.current_year.name if self.current_year else "2024/2025"
            )
            
            if not scores.exists():
                return {'error': 'No scores available yet'}
            
            # Calculate statistics
            total_score = scores.aggregate(Sum('total'))['total__sum'] or 0
            avg_score = scores.aggregate(Avg('total'))['total__avg'] or 0
            subject_count = scores.count()
            
            # Subject-wise breakdown
            subject_scores = []
            for score in scores.select_related('subject'):
                subject_scores.append({
                    'subject': score.subject.name,
                    'score': score.total,
                    'grade': score.grade,
                    'ca_total': score.ca_total,
                    'exam': score.exam
                })
            
            # Determine grade
            if avg_score >= 70:
                overall_grade = "Excellent"
            elif avg_score >= 60:
                overall_grade = "Very Good"
            elif avg_score >= 50:
                overall_grade = "Good"
            elif avg_score >= 40:
                overall_grade = "Satisfactory"
            else:
                overall_grade = "Needs Improvement"
            
            # Calculate class position
            class_students = Student.objects.filter(
                current_class=self.student.current_class,
                status='ACTIVE'
            )
            
            positions = []
            for s in class_students:
                s_total = Score.objects.filter(
                    student=s,
                    academic_year=self.current_year.name if self.current_year else "2024/2025"
                ).aggregate(Sum('total'))['total__sum'] or 0
                positions.append((s.id, s_total))
            
            positions.sort(key=lambda x: x[1], reverse=True)
            position = 1
            for i, (sid, _) in enumerate(positions, 1):
                if sid == self.student.id:
                    position = i
                    break
            
            return {
                'scores': subject_scores,
                'average_score': round(avg_score, 1),
                'total_score': total_score,
                'subject_count': subject_count,
                'overall_grade': overall_grade,
                'position': position,
                'total_students': len(positions),
                'strongest_subject': max(subject_scores, key=lambda x: x['score'])['subject'] if subject_scores else None,
                'weakest_subject': min(subject_scores, key=lambda x: x['score'])['subject'] if subject_scores else None,
            }
            
        except Exception as e:
            logger.error(f"Error getting performance data: {str(e)}")
            return {'error': 'Unable to retrieve performance data'}
    
    def _get_attendance_data(self) -> Dict[str, Any]:
        """Get student attendance data"""
        try:
            # In production, query actual attendance model
            # For demo, generate realistic attendance based on performance
            scores = Score.objects.filter(
                student=self.student,
                academic_year=self.current_year.name if self.current_year else "2024/2025"
            )
            
            # Simulate attendance based on performance
            if scores.exists():
                avg_score = scores.aggregate(Avg('total'))['total__avg'] or 0
                # Higher performing students tend to have better attendance
                base_rate = 75 + (avg_score / 100) * 20
                attendance_rate = min(98, max(70, base_rate))
            else:
                attendance_rate = 85  # Default
            
            present_days = int(attendance_rate / 100 * 20)
            absent_days = 20 - present_days
            
            return {
                'attendance_rate': round(attendance_rate, 1),
                'present_days': present_days,
                'absent_days': absent_days,
                'total_days': 20,
                'term': self.current_term.term if self.current_term else 1,
                'status': 'Good' if attendance_rate >= 85 else 'Needs Improvement'
            }
            
        except Exception as e:
            logger.error(f"Error getting attendance data: {str(e)}")
            return {'error': 'Unable to retrieve attendance data'}
    
    def _get_fee_data(self) -> Dict[str, Any]:
        """Get student fee data"""
        try:
            fees = StudentFee.objects.filter(student=self.student)
            
            if not fees.exists():
                return {'error': 'No fee records found'}
            
            total_fees = fees.aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            paid_fees = fees.filter(is_paid=True).aggregate(Sum('amount_owed'))['amount_owed__sum'] or 0
            outstanding = total_fees - paid_fees
            
            fee_details = []
            for fee in fees:
                fee_details.append({
                    'name': fee.fee.name,
                    'amount': float(fee.amount_owed),
                    'status': 'Paid' if fee.is_paid else 'Outstanding',
                    'due_date': fee.due_date.strftime('%d %b %Y') if fee.due_date else 'N/A'
                })
            
            return {
                'total_fees': float(total_fees),
                'paid_amount': float(paid_fees),
                'outstanding': float(outstanding),
                'fee_details': fee_details,
                'payment_status': 'All Paid' if outstanding == 0 else 'Has Outstanding Balance'
            }
            
        except Exception as e:
            logger.error(f"Error getting fee data: {str(e)}")
            return {'error': 'Unable to retrieve fee data'}
    
    def _get_exam_data(self) -> Dict[str, Any]:
        """Get upcoming exam information"""
        try:
            # Get current and upcoming exams
            # For demo, generate exam schedule based on term
            current_term = self.current_term.term if self.current_term else 1
            next_term = current_term + 1 if current_term < 3 else 1
            
            # Generate exam schedule (simulated)
            exam_schedule = []
            subjects = Subject.objects.all()[:4]
            
            for i, subject in enumerate(subjects):
                exam_schedule.append({
                    'subject': subject.name,
                    'date': (datetime.now() + timedelta(days=7 + i * 2)).strftime('%d %b %Y'),
                    'time': f"{9 + i}:00 AM",
                    'duration': '2 hours'
                })
            
            return {
                'current_term': current_term,
                'next_term': next_term,
                'exam_schedule': exam_schedule,
                'next_exam': exam_schedule[0] if exam_schedule else None,
                'preparation_tips': [
                    'Review all class notes',
                    'Complete past questions',
                    'Study with classmates',
                    'Get enough rest before exams'
                ]
            }
            
        except Exception as e:
            logger.error(f"Error getting exam data: {str(e)}")
            return {'error': 'Unable to retrieve exam data'}
    
    def _get_homework_data(self) -> Dict[str, Any]:
        """Get homework/assignment information"""
        try:
            # In production, query actual homework model
            # For demo, generate based on performance
            scores = Score.objects.filter(
                student=self.student,
                academic_year=self.current_year.name if self.current_year else "2024/2025"
            )
            
            homework_list = []
            for score in scores.select_related('subject')[:5]:
                if score.total < 50:
                    homework_list.append({
                        'subject': score.subject.name,
                        'topic': f"Review and practice {score.subject.name} concepts",
                        'priority': 'High' if score.total < 40 else 'Medium'
                    })
                else:
                    homework_list.append({
                        'subject': score.subject.name,
                        'topic': f"Complete enrichment exercise in {score.subject.name}",
                        'priority': 'Low'
                    })
            
            return {
                'homework_count': len(homework_list),
                'homework_list': homework_list,
                'next_due_date': (datetime.now() + timedelta(days=3)).strftime('%d %b %Y')
            }
            
        except Exception as e:
            logger.error(f"Error getting homework data: {str(e)}")
            return {'error': 'Unable to retrieve homework data'}
    
    def _get_summary_data(self) -> Dict[str, Any]:
        """Get comprehensive student summary"""
        performance = self._get_performance_data()
        attendance = self._get_attendance_data()
        fees = self._get_fee_data()
        
        return {
            'student_name': self.student.full_name(),
            'class': str(self.student.current_class),
            'performance': performance,
            'attendance': attendance,
            'fees': fees,
            'student_status': self.student.status
        }
    
    def _get_general_data(self, question: str) -> Dict[str, Any]:
        """Get general student information"""
        return {
            'student_name': self.student.full_name(),
            'class': str(self.student.current_class),
            'admission_number': self.student.admission_number,
            'guardian': self.guardian.full_name(),
            'enrollment_date': self.student.enrollment_date.strftime('%d %b %Y')
        }
    
    def _generate_response(self, question: str, query_type: str, data: Dict) -> str:
        """Generate a friendly, natural language response"""
        if data.get('error'):
            return f"I'm sorry, I couldn't find that information. {data['error']}"
        
        # Use AI to generate a friendly response if data is available
        try:
            prompt = self._build_response_prompt(question, query_type, data)
            response = self.llm.generate(
                prompt=prompt,
                system_prompt="You are a friendly, helpful school assistant for parents. Provide clear, encouraging responses. Be warm and professional. Never fabricate data - only use what's provided.",
                temperature=0.7,
                max_tokens=300
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating AI response: {str(e)}")
            # Fallback to template responses
            return self._get_template_response(query_type, data)
    
    def _build_response_prompt(self, question: str, query_type: str, data: Dict) -> str:
        """Build prompt for AI response generation"""
        prompt = f"""
        Parent asked: "{question}"
        
        Available data:
        {self._format_data_for_prompt(data)}
        
        Generate a warm, encouraging, and informative response for the parent.
        Use the exact data provided - do not fabricate numbers.
        Be professional but approachable.
        """
        return prompt
    
    def _format_data_for_prompt(self, data: Dict) -> str:
        """Format data for prompt"""
        import json
        return json.dumps(data, indent=2, default=str)
    
    def _get_template_response(self, query_type: str, data: Dict) -> str:
        """Get template response based on query type"""
        if query_type == 'performance':
            student_name = self.student.first_name
            avg = data.get('average_score', 0)
            grade = data.get('overall_grade', 'Not available')
            position = data.get('position', 0)
            total = data.get('total_students', 0)
            
            response = f"Hi, I'm looking at {student_name}'s academic performance. "
            response += f"Currently, {student_name} has an average score of {avg}%, which is considered '{grade}'. "
            if position > 0 and total > 0:
                response += f"{student_name} is currently ranked {position} out of {total} students in their class."
            
            # Add strongest and weakest subjects
            strongest = data.get('strongest_subject')
            weakest = data.get('weakest_subject')
            if strongest and weakest:
                response += f" Their strongest subject is {strongest}, and they might need some extra support in {weakest}."
            
            return response
            
        elif query_type == 'attendance':
            student_name = self.student.first_name
            rate = data.get('attendance_rate', 0)
            present = data.get('present_days', 0)
            absent = data.get('absent_days', 0)
            
            response = f"Regarding {student_name}'s attendance: "
            response += f"They have attended {present} out of {present + absent} days this term, "
            response += f"which is a {rate}% attendance rate. "
            
            if rate >= 85:
                response += "This is excellent attendance! Keep up the good work."
            elif rate >= 70:
                response += "Attendance is good. Regular attendance helps with learning."
            else:
                response += "I notice attendance could be improved. Regular attendance is important for academic success."
            
            return response
            
        elif query_type == 'fees':
            student_name = self.student.first_name
            outstanding = data.get('outstanding', 0)
            total = data.get('total_fees', 0)
            paid = data.get('paid_amount', 0)
            
            response = f"Regarding fee payments for {student_name}: "
            response += f"Total fees are ₦{total:,.2f}, of which ₦{paid:,.2f} has been paid. "
            
            if outstanding > 0:
                response += f"The outstanding balance is ₦{outstanding:,.2f}. "
                response += "I recommend settling this balance at your earliest convenience."
            else:
                response += "All fees are fully paid up. Thank you for your prompt payment."
            
            return response
            
        elif query_type == 'exams':
            student_name = self.student.first_name
            next_exam = data.get('next_exam')
            
            response = f"For {student_name}'s upcoming examinations: "
            
            if next_exam:
                response += f"The next exam is in {next_exam['subject']} on {next_exam['date']} at {next_exam['time']}. "
            else:
                response += "I don't have exam information available at this time. "
            
            tips = data.get('preparation_tips', [])
            if tips:
                response += f"Here are some preparation tips: {', '.join(tips)}."
            
            return response
            
        elif query_type == 'summary':
            student_name = self.student.first_name
            performance = data.get('performance', {})
            fees = data.get('fees', {})
            
            response = f"Hi! Here's a quick summary for {student_name}:\n\n"
            response += f"📚 Academic Performance: Average score of {performance.get('average_score', 0)}% ({performance.get('overall_grade', 'N/A')})\n"
            response += f"📊 Attendance: {data.get('attendance', {}).get('attendance_rate', 0)}%\n"
            response += f"💰 Fees: ₦{fees.get('outstanding', 0):,.2f} outstanding\n\n"
            response += "Would you like more details on any specific area?"
            
            return response
        
        else:
            student_name = self.student.first_name
            return f"Hi! I'm here to help you with information about {student_name}. I can tell you about their academic performance, attendance, fees, exams, and more. What would you like to know?"
    
    def _log_query(self, question: str, response: str, query_type: str):
        """Log the parent query for analytics"""
        try:
            ParentQueryHistory.objects.create(
                guardian=self.guardian,
                student=self.student,
                query_type=query_type,
                question=question,
                response=response
            )
        except Exception as e:
            logger.error(f"Error logging query: {str(e)}")