"""
Notification Service - Send notifications via various channels
"""

import logging
from datetime import datetime  # ADD THIS IMPORT
from typing import List, Dict, Any, Optional
from django.core.mail import send_mail
from django.conf import settings
from apps.automation.models import AutomatedMessage

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Send notifications via email, SMS, WhatsApp, and in-app
    """
    
    def send_notification(
        self,
        recipient: List[str],
        subject: str,
        content: str,
        channel: str = 'EMAIL',
        scheduled_for: Optional[datetime] = None,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Send notification through specified channel
        """
        try:
            if channel == 'EMAIL':
                return self._send_email(recipient, subject, content)
            elif channel == 'SMS':
                return self._send_sms(recipient, content)
            elif channel == 'WHATSAPP':
                return self._send_whatsapp(recipient, content)
            else:
                logger.warning(f"Unsupported channel: {channel}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending notification: {str(e)}")
            return False
    
    def _send_email(self, recipients: List[str], subject: str, content: str) -> bool:
        """
        Send email notification
        """
        try:
            from django.core.mail import EmailMultiAlternatives
            
            # Send simple email
            send_mail(
                subject=subject,
                message=content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=recipients,
                fail_silently=False,
            )
            
            # Log the message
            AutomatedMessage.objects.create(
                recipient_type='EMAIL',
                recipient=recipients,
                subject=subject,
                content=content,
                channel='EMAIL',
                status='SENT',
                sent_at=datetime.now()
            )
            
            logger.info(f"Email sent to {recipients}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            AutomatedMessage.objects.create(
                recipient_type='EMAIL',
                recipient=recipients,
                subject=subject,
                content=content,
                channel='EMAIL',
                status='FAILED',
                error_message=str(e)
            )
            return False
    
    def _send_sms(self, recipients: List[str], content: str) -> bool:
        """
        Send SMS notification
        """
        try:
            # TODO: Integrate with SMS provider
            logger.info(f"SMS would be sent to {recipients}")
            
            AutomatedMessage.objects.create(
                recipient_type='SMS',
                recipient=recipients,
                subject='SMS Notification',
                content=content[:160],
                channel='SMS',
                status='SENT',
                sent_at=datetime.now()
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending SMS: {str(e)}")
            return False
    
    def _send_whatsapp(self, recipients: List[str], content: str) -> bool:
        """
        Send WhatsApp notification
        """
        try:
            # TODO: Integrate with WhatsApp Business API
            logger.info(f"WhatsApp message would be sent to {recipients}")
            
            AutomatedMessage.objects.create(
                recipient_type='WHATSAPP',
                recipient=recipients,
                subject='WhatsApp Notification',
                content=content,
                channel='WHATSAPP',
                status='SENT',
                sent_at=datetime.now()
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error sending WhatsApp: {str(e)}")
            return False

    def send_bulk_notification(
        self,
        recipients: List[str],
        subject: str,
        content: str,
        channel: str = 'EMAIL'
    ) -> Dict[str, Any]:
        """
        Send bulk notifications
        """
        results = {
            'total': len(recipients),
            'sent': 0,
            'failed': 0,
            'failed_recipients': []
        }
        
        for recipient in recipients:
            success = self.send_notification(
                recipient=[recipient],
                subject=subject,
                content=content,
                channel=channel
            )
            
            if success:
                results['sent'] += 1
            else:
                results['failed'] += 1
                results['failed_recipients'].append(recipient)
        
        return results