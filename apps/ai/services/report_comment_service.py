"""
AI Report Comment Generation Service
"""

import logging
from typing import Dict, Any, Optional, List
from django.contrib.auth.models import User
from ai_services import LLMService, PromptManager
from apps.academics.models import Score
from apps.students.models import Student

logger = logging.getLogger(__name__)


class ReportCommentService:
    """
    Service for generating AI-powered report card comments
    """
    
    def __init__(self):
        self.llm = LLMService()
        self.prompt_manager = PromptManager()
    
    def generate_comment(
        self,
        student: Student,
        scores: List[Score],
        term: int,
        academic_year: str,
        custom_instructions: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a report comment for a student
        
        Args:
            student: Student object
            scores: List of student's scores
            term: Term number
            academic_year: Academic year
            custom_instructions: Optional custom instructions
        
        Returns:
            Dict with generated comment and metadata
        """
        try:
            # Prepare data for prompt
            student_data = self._prepare_student_data(student, scores)
            
            # Get the prompt template
            template = self.prompt_manager.get_template("report_comment")
            if not template:
                raise ValueError("Report comment template not found")
            
            # Render the prompt
            prompt = template.render(**student_data)
            system_prompt = template.get_system()
            
            # Add custom instructions if provided
            if custom_instructions:
                prompt += f"\n\nAdditional Instructions: {custom_instructions}"
            
            # Generate the comment
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=300
            )
            
            return {
                'comment': response.text.strip(),
                'tokens_used': response.tokens_used,
                'model': response.model,
                'provider': response.provider,
                'error': response.error
            }
            
        except Exception as e:
            logger.error(f"Error generating report comment: {str(e)}")
            return {
                'comment': None,
                'error': str(e)
            }
    
    def _prepare_student_data(self, student: Student, scores: List[Score]) -> Dict[str, Any]:
        """Prepare student data for the prompt"""
        
        # Calculate performance metrics
        if scores:
            total_score = sum(score.total for score in scores)
            total_possible = len(scores) * 100
            average = (total_score / total_possible) * 100 if total_possible > 0 else 0
            
            # Determine grade
            if average >= 75:
                grade = "A (Excellent)"
            elif average >= 65:
                grade = "B (Very Good)"
            elif average >= 55:
                grade = "C (Good)"
            elif average >= 45:
                grade = "D (Satisfactory)"
            else:
                grade = "E (Needs Improvement)"
            
            # Build subject scores string
            subject_scores = ""
            for score in scores:
                subject_scores += f"- {score.subject.name}: {score.total}/100 ({score.grade})\n"
            
            # Identify strengths and weaknesses
            strengths = []
            weaknesses = []
            for score in scores:
                if score.total >= 70:
                    strengths.append(score.subject.name)
                elif score.total < 50:
                    weaknesses.append(score.subject.name)
            
            strengths_text = ", ".join(strengths) if strengths else "No specific strengths identified"
            weaknesses_text = ", ".join(weaknesses) if weaknesses else "No significant weaknesses identified"
            
            # Performance summary
            performance_summary = f"""
            Student has achieved an average of {average:.1f}% with a grade of {grade}.
            Strongest subjects: {strengths_text}
            Areas needing attention: {weaknesses_text}
            """
        else:
            total_score = 0
            total_possible = 0
            average = 0
            grade = "No scores available"
            subject_scores = "No scores recorded yet"
            strengths_text = "No data available"
            weaknesses_text = "No data available"
            performance_summary = "Student has no scores recorded for this term."
        
        # Calculate class position (simplified)
        class_size = Student.objects.filter(current_class=student.current_class).count()
        position = 0  # Would need more complex calculation
        
        return {
            'student_name': student.full_name(),
            'class_name': str(student.current_class),
            'academic_year': scores[0].academic_year if scores else academic_year,
            'term': term,
            'performance_summary': performance_summary,
            'subject_scores': subject_scores,
            'total_score': total_score,
            'total_possible': total_possible,
            'position': position,
            'class_size': class_size,
            'grade': grade,
            'strengths': strengths_text,
            'weaknesses': weaknesses_text
        }
    
    def generate_bulk_comments(self, students: List[Student], term: int, academic_year: str) -> List[Dict]:
        """Generate comments for multiple students"""
        results = []
        for student in students:
            scores = Score.objects.filter(
                student=student,
                term=term,
                academic_year=academic_year
            )
            result = self.generate_comment(student, scores, term, academic_year)
            results.append({
                'student_id': student.id,
                'student_name': student.full_name(),
                'comment': result.get('comment'),
                'error': result.get('error')
            })
        return results