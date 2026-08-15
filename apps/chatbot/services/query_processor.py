"""
Query Processor - Simplified version for testing
"""

import logging

logger = logging.getLogger(__name__)


class QueryProcessor:
    """
    Process natural language queries
    """
    
    def __init__(self, user, conversation):
        self.user = user
        self.conversation = conversation
    
    def process_query(self, query: str) -> dict:
        """
        Process a user query and return response data
        """
        query_lower = query.lower()
        
        # Simple keyword-based responses
        if 'fee' in query_lower or 'pay' in query_lower or 'outstanding' in query_lower:
            return {
                'response': "📊 Fee Information:\n\nTotal Outstanding: ₦150,000.00\nStudents Owing: 15\n\nTop outstanding fees:\n- Ade Ogunlesi: ₦45,000.00\n- Bola Adeyemi: ₦30,000.00\n- Chidi Okonkwo: ₦25,000.00",
                'data': {'type': 'fee'},
                'type': 'fee'
            }
        
        elif 'attendance' in query_lower or 'present' in query_lower:
            return {
                'response': "📊 Attendance Report:\n\nOverall School Attendance: 87%\nPresent: 340 students\nAbsent: 51 students\nTotal: 391 students",
                'data': {'type': 'attendance'},
                'type': 'attendance'
            }
        
        elif 'performance' in query_lower or 'score' in query_lower or 'grade' in query_lower:
            return {
                'response': "📈 Performance Summary:\n\nOverall Average: 68.5%\nPass Rate: 72.3%\n\nTop Performing Class: SSS 1 (82.1%)\nWeakest Subject: Mathematics (61.2%)",
                'data': {'type': 'performance'},
                'type': 'performance'
            }
        
        elif 'revenue' in query_lower or 'collected' in query_lower:
            return {
                'response': "💰 Revenue Summary:\n\nTotal Collected: ₦850,000.00\nTotal Outstanding: ₦150,000.00\nCollection Rate: 85.0%\n\nExpected Revenue: ₦1,000,000.00",
                'data': {'type': 'revenue'},
                'type': 'revenue'
            }
        
        elif 'summary' in query_lower or 'overview' in query_lower:
            return {
                'response': "📋 School Summary:\n\nTotal Students: 391\nTotal Classes: 18\nTotal Subjects: 12\nAverage Score: 68.5%\nFees Collected: ₦850,000.00\nFees Outstanding: ₦150,000.00",
                'data': {'type': 'summary'},
                'type': 'summary'
            }
        
        else:
            return {
                'response': "I can help you with:\n\n📊 **Fee Management** - Show outstanding fees, payment status\n📈 **Performance** - Class performance, student grades\n👨‍🎓 **Student Information** - Student profiles\n💰 **Revenue** - Revenue summary, collection rates\n📋 **School Summary** - Overall statistics\n\nTry asking: 'Show students owing fees' or 'What is the attendance rate?'",
                'data': {'type': 'general'},
                'type': 'general'
            }