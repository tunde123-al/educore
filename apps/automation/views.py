"""
Automation Views
"""

import json
import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import AutomationRule, AutomationJob, AutomatedMessage
from .services.automation_engine import AutomationEngine
from .tasks import (
    process_fee_reminders,
    process_academic_warnings,
    generate_weekly_report,
    generate_monthly_report,
    generate_principal_summary,
    run_all_automations
)

logger = logging.getLogger(__name__)


@login_required
def automation_dashboard(request):
    """
    Automation dashboard
    """
    # Get recent jobs
    recent_jobs = AutomationJob.objects.all().order_by('-created_at')[:10]
    
    # Get pending messages
    pending_messages = AutomatedMessage.objects.filter(status='PENDING').count()
    
    # Get statistics
    total_messages = AutomatedMessage.objects.count()
    total_jobs = AutomationJob.objects.count()
    
    context = {
        'recent_jobs': recent_jobs,
        'pending_messages': pending_messages,
        'total_messages': total_messages,
        'total_jobs': total_jobs,
    }
    
    return render(request, 'automation/dashboard.html', context)


@login_required
def run_automation(request, task_name):
    """
    Run a specific automation task
    """
    if not request.user.is_staff:
        messages.error(request, 'Only staff can run automation tasks')
        return redirect('automation_dashboard')
    
    try:
        if task_name == 'fee_reminders':
            task = process_fee_reminders.delay()
            messages.success(request, f'Fee reminders task started (ID: {task.id})')
        elif task_name == 'academic_warnings':
            task = process_academic_warnings.delay()
            messages.success(request, f'Academic warnings task started (ID: {task.id})')
        elif task_name == 'weekly_report':
            task = generate_weekly_report.delay()
            messages.success(request, f'Weekly report task started (ID: {task.id})')
        elif task_name == 'monthly_report':
            task = generate_monthly_report.delay()
            messages.success(request, f'Monthly report task started (ID: {task.id})')
        elif task_name == 'principal_summary':
            task = generate_principal_summary.delay()
            messages.success(request, f'Principal summary task started (ID: {task.id})')
        elif task_name == 'all':
            task = run_all_automations.delay()
            messages.success(request, f'All automation tasks started (ID: {task.id})')
        else:
            messages.error(request, f'Unknown task: {task_name}')
            
    except Exception as e:
        messages.error(request, f'Error running task: {str(e)}')
    
    return redirect('automation_dashboard')


@login_required
def job_details(request, job_id):
    """
    View job details
    """
    job = get_object_or_404(AutomationJob, id=job_id)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'status': job.get_status_display(),
            'job_type': job.get_job_type_display(),
            'results': job.results,
            'error_message': job.error_message,
            'started_at': job.started_at.isoformat() if job.started_at else None,
            'completed_at': job.completed_at.isoformat() if job.completed_at else None,
        })
    
    context = {
        'job': job,
    }
    return render(request, 'automation/job_details.html', context)


@login_required
def message_log(request):
    """
    View message log
    """
    messages_list = AutomatedMessage.objects.all().order_by('-created_at')[:50]
    
    context = {
        'messages': messages_list,
    }
    return render(request, 'automation/messages.html', context)


@login_required
def automation_rules(request):
    """
    Manage automation rules
    """
    rules = AutomationRule.objects.all()
    
    if request.method == 'POST':
        # Create or update rule
        pass
    
    context = {
        'rules': rules,
    }
    return render(request, 'automation/rules.html', context)


@login_required
def get_automation_status(request):
    """
    Get automation system status
    """
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        pending_jobs = AutomationJob.objects.filter(status='PENDING').count()
        running_jobs = AutomationJob.objects.filter(status='RUNNING').count()
        completed_jobs = AutomationJob.objects.filter(status='COMPLETED').count()
        failed_jobs = AutomationJob.objects.filter(status='FAILED').count()
        
        return JsonResponse({
            'pending': pending_jobs,
            'running': running_jobs,
            'completed': completed_jobs,
            'failed': failed_jobs,
            'total': pending_jobs + running_jobs + completed_jobs + failed_jobs
        })
    
    return JsonResponse({'error': 'Invalid request'}, status=400)