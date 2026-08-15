"""
Celery Tasks for Automation
"""

import logging
from celery import shared_task
from django.utils import timezone
from datetime import datetime, timedelta
from apps.automation.services.automation_engine import AutomationEngine

logger = logging.getLogger(__name__)


@shared_task
def process_fee_reminders():
    """
    Celery task to process fee reminders
    """
    logger.info("Starting fee reminder task")
    engine = AutomationEngine()
    result = engine.run_fee_reminders()
    logger.info(f"Fee reminder task completed: {result}")
    return result


@shared_task
def process_academic_warnings():
    """
    Celery task to process academic warnings
    """
    logger.info("Starting academic warnings task")
    engine = AutomationEngine()
    result = engine.run_academic_warnings()
    logger.info(f"Academic warnings task completed: {result}")
    return result


@shared_task
def generate_weekly_report():
    """
    Celery task to generate weekly report
    """
    logger.info("Starting weekly report generation")
    engine = AutomationEngine()
    result = engine.generate_weekly_report()
    logger.info(f"Weekly report generation completed: {result}")
    return result


@shared_task
def generate_monthly_report():
    """
    Celery task to generate monthly report
    """
    logger.info("Starting monthly report generation")
    engine = AutomationEngine()
    result = engine.generate_monthly_report()
    logger.info(f"Monthly report generation completed: {result}")
    return result


@shared_task
def generate_principal_summary():
    """
    Celery task to generate principal summary
    """
    logger.info("Starting principal summary generation")
    engine = AutomationEngine()
    result = engine.generate_principal_summary()
    logger.info(f"Principal summary generation completed: {result}")
    return result


@shared_task
def run_all_automations():
    """
    Run all automation tasks
    """
    logger.info("Starting all automation tasks")
    
    tasks = [
        process_fee_reminders.delay(),
        process_academic_warnings.delay(),
        generate_weekly_report.delay(),
        generate_monthly_report.delay(),
        generate_principal_summary.delay(),
    ]
    
    logger.info(f"Scheduled {len(tasks)} automation tasks")
    return {
        'tasks_scheduled': len(tasks),
        'task_ids': [task.id for task in tasks]
    }


@shared_task
def send_scheduled_messages():
    """
    Send scheduled messages
    """
    from apps.automation.models import AutomatedMessage
    
    now = timezone.now()
    scheduled_messages = AutomatedMessage.objects.filter(
        status='SCHEDULED',
        scheduled_for__lte=now
    )
    
    count = scheduled_messages.count()
    logger.info(f"Sending {count} scheduled messages")
    
    for message in scheduled_messages:
        try:
            # Send the message
            # This would use the notification service
            message.status = 'SENT'
            message.sent_at = now
            message.save()
        except Exception as e:
            logger.error(f"Error sending scheduled message {message.id}: {str(e)}")
            message.status = 'FAILED'
            message.error_message = str(e)
            message.save()
    
    return {
        'sent': count,
        'timestamp': now.isoformat()
    }