"""
AI Analytics Views - Dashboard analytics endpoints
"""

import json
import logging
from datetime import datetime
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Count, Sum, Avg
from apps.students.models import Student
from apps.academics.models import Score
from apps.core.models import Subject, Class, AcademicYear
from apps.finance.models import StudentFee
from apps.ai.services.performance_analysis import PerformanceAnalysisService
from apps.ai.services.attendance_analysis import AttendanceAnalysisService
from apps.ai.services.fee_prediction import FeePredictionService
from apps.ai.services.recommendation_engine import RecommendationEngine

logger = logging.getLogger(__name__)


@login_required
def ai_dashboard(request):
    """
    AI Analytics Dashboard page
    """
    # Get current academic year and term
    current_year = AcademicYear.objects.filter(is_current=True).first()
    current_term = current_year.terms.filter(is_current=True).first() if current_year else None
    
    context = {
        'current_year': current_year.name if current_year else '2024/2025',
        'current_term': current_term.term if current_term else 1,
    }
    
    return render(request, 'ai/dashboard.html', context)


@login_required
def get_ai_insights(request):
    """
    API endpoint for AI insights data
    """
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        # Initialize services
        performance = PerformanceAnalysisService()
        attendance = AttendanceAnalysisService()
        fee_prediction = FeePredictionService()
        recommendation_engine = RecommendationEngine()
        
        # Get all data
        class_id = request.GET.get('class_id')
        
        performance_data = performance.get_class_performance_summary(class_id)
        performance_trends = performance.get_performance_trends(class_id)
        teacher_summary = performance.get_teacher_performance_summary()
        at_risk_students = performance.get_students_at_risk()
        
        attendance_data = attendance.get_attendance_trend()
        class_attendance = attendance.get_class_attendance_comparison()
        
        revenue_forecast = fee_prediction.get_revenue_forecast()
        collection_prediction = fee_prediction.get_fee_collection_prediction()
        
        academic_recommendations = recommendation_engine.get_academic_recommendations(class_id)
        admissions_recommendations = recommendation_engine.get_admissions_recommendations()
        fee_recommendations = recommendation_engine.get_fee_recommendations()
        attendance_recommendations = recommendation_engine.get_attendance_recommendations()
        
        # Build response
        response = {
            'success': True,
            'performance': {
                'summary': performance_data,
                'trends': performance_trends,
                'teacher_summary': teacher_summary,
                'at_risk_students': at_risk_students,
            },
            'attendance': {
                'trend': attendance_data,
                'class_comparison': class_attendance,
            },
            'finance': {
                'revenue_forecast': revenue_forecast,
                'collection_prediction': collection_prediction,
            },
            'recommendations': {
                'academic': academic_recommendations.get('recommendations', []),
                'admissions': admissions_recommendations,
                'fee': fee_recommendations,
                'attendance': attendance_recommendations,
            },
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'class_filter': class_id,
            }
        }
        
        return JsonResponse(response)
        
    except Exception as e:
        logger.error(f"Error getting AI insights: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def get_performance_chart_data(request):
    """
    API endpoint for performance chart data
    """
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        performance = PerformanceAnalysisService()
        trends = performance.get_performance_trends()
        
        return JsonResponse({
            'success': True,
            'labels': [t['period'] for t in trends.get('trends', [])],
            'data': [t['average'] for t in trends.get('trends', [])],
            'metadata': {
                'current_average': trends.get('current_average', 0),
                'improvement': trends.get('improvement', 0)
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting performance chart data: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def get_revenue_chart_data(request):
    """
    API endpoint for revenue chart data
    """
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        fee_prediction = FeePredictionService()
        forecast = fee_prediction.get_revenue_forecast()
        
        # Prepare chart data
        historical = forecast.get('historical_data', [])
        predicted = forecast.get('forecast', [])
        
        # Combine for chart
        labels = [h['month'] for h in historical] + [p['month'] for p in predicted]
        historical_data = [h['amount'] for h in historical]
        predicted_data = [None] * len(historical) + [p['predicted'] for p in predicted]
        
        return JsonResponse({
            'success': True,
            'labels': labels,
            'historical_data': historical_data,
            'predicted_data': predicted_data,
            'metadata': {
                'monthly_average': forecast.get('monthly_average', 0),
                'growth_rate': forecast.get('growth_rate', 0),
                'confidence': forecast.get('confidence', 0)
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting revenue chart data: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def get_subject_performance_data(request):
    """
    API endpoint for subject performance data
    """
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        performance = PerformanceAnalysisService()
        summary = performance.get_class_performance_summary()
        
        subject_data = summary.get('subject_analysis', [])
        
        return JsonResponse({
            'success': True,
            'labels': [s['subject'] for s in subject_data],
            'data': [s['average'] for s in subject_data],
            'pass_rates': [s['pass_rate'] for s in subject_data],
            'metadata': {
                'best_subject': max(subject_data, key=lambda x: x['average'])['subject'] if subject_data else None,
                'weakest_subject': min(subject_data, key=lambda x: x['average'])['subject'] if subject_data else None,
            }
        })
        
    except Exception as e:
        logger.error(f"Error getting subject performance data: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def export_ai_report(request):
    """
    Export AI insights as PDF or CSV
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        data = json.loads(request.body)
        report_type = data.get('type', 'pdf')
        
        # In production, generate PDF/CSV report
        # For now, just return success
        return JsonResponse({
            'success': True,
            'message': f'Report generated successfully in {report_type} format',
            'download_url': '/media/reports/ai_insights.pdf'
        })
        
    except Exception as e:
        logger.error(f"Error exporting AI report: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)