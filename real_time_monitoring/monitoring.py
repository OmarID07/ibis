"""
Real-Time Monitoring & Alert System
Handles event streaming, threshold monitoring, and notification dispatch
"""
import logging
from typing import Dict, List, Any, Optional
from django.utils import timezone
from django.core.mail import send_mail
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from datetime import datetime, timedelta
from celery import shared_task
import json

from intelligence.models import Entity, Indicator, Pattern, AnalysisReport
from threat_analysis.engine import ThreatAnalysisEngine

logger = logging.getLogger(__name__)


class AlertManager:
    """Manages alert creation, thresholds, and dispatching"""
    
    ALERT_LEVELS = {
        'critical': 1,
        'high': 2,
        'medium': 3,
        'low': 4,
        'info': 5,
    }
    
    def __init__(self):
        self.channel_layer = get_channel_layer()
        self.threat_engine = ThreatAnalysisEngine()
        self.email_enabled = getattr(settings, 'ALERT_EMAIL_ENABLED', False)
        self.websocket_enabled = getattr(settings, 'ALERT_WEBSOCKET_ENABLED', True)
    
    def create_alert(self, alert_type: str, severity: str, title: str, 
                    description: str, related_entity_id: Optional[str] = None,
                    metadata: Dict = None) -> Dict[str, Any]:
        """Create and dispatch an alert"""
        
        alert = {
            'id': f"alert_{timezone.now().timestamp()}",
            'timestamp': timezone.now().isoformat(),
            'type': alert_type,
            'severity': severity,
            'title': title,
            'description': description,
            'related_entity_id': related_entity_id,
            'metadata': metadata or {},
            'status': 'active',
            'dismissed': False,
        }
        
        # Dispatch alert
        self.dispatch_alert(alert)
        
        logger.info(f"Alert created: {title} [{severity}]")
        
        return alert
    
    def dispatch_alert(self, alert: Dict[str, Any]):
        """Send alert to multiple channels"""
        
        # WebSocket for real-time UI updates
        if self.websocket_enabled:
            self._dispatch_websocket(alert)
        
        # Email for critical alerts
        if self.email_enabled and alert['severity'] in ['critical', 'high']:
            self._dispatch_email(alert)
        
        # Log alerts
        self._log_alert(alert)
    
    def _dispatch_websocket(self, alert: Dict[str, Any]):
        """Send alert via WebSocket"""
        try:
            async_to_sync(self.channel_layer.group_send)(
                'alerts',
                {
                    'type': 'alert_message',
                    'alert': alert
                }
            )
        except Exception as e:
            logger.error(f"WebSocket dispatch failed: {e}")
    
    def _dispatch_email(self, alert: Dict[str, Any]):
        """Send alert via email"""
        try:
            subject = f"[{alert['severity'].upper()}] {alert['title']}"
            message = f"""
            Severity: {alert['severity']}
            Time: {alert['timestamp']}
            
            {alert['description']}
            
            Related Entity: {alert['related_entity_id']}
            """
            
            recipient_list = getattr(settings, 'ALERT_EMAIL_RECIPIENTS', [])
            
            if recipient_list:
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list)
        except Exception as e:
            logger.error(f"Email dispatch failed: {e}")
    
    def _log_alert(self, alert: Dict[str, Any]):
        """Log alert to database or file"""
        logger.warning(f"ALERT [{alert['severity']}]: {alert['title']}")


class MonitoringEngine:
    """Continuous monitoring engine for entities and patterns"""
    
    def __init__(self):
        self.alert_manager = AlertManager()
        self.threat_engine = ThreatAnalysisEngine()
        self.monitoring_interval = 300  # 5 minutes
    
    def monitor_entity_changes(self):
        """Monitor entities for significant changes"""
        
        # Get entities updated in last interval
        cutoff_time = timezone.now() - timedelta(seconds=self.monitoring_interval)
        changed_entities = Entity.objects.filter(updated_at__gte=cutoff_time)
        
        for entity in changed_entities:
            # Re-analyze threat level
            threat_level, threat_score = self.threat_engine.analyze_entity_threat_level(entity)
            
            # Check if threat level increased
            if entity.threat_level != threat_level:
                change_alert = {
                    'type': 'threat_level_change',
                    'severity': threat_level,
                    'title': f'Threat Level Changed: {entity.name}',
                    'description': f'Entity threat level changed from {entity.threat_level} to {threat_level}',
                    'related_entity_id': str(entity.id)
                }
                self.alert_manager.create_alert(**change_alert)
                
                # Update entity
                entity.threat_level = threat_level
                entity.save()
    
    def monitor_indicator_activity(self):
        """Monitor indicators for new detections or escalations"""
        
        cutoff_time = timezone.now() - timedelta(seconds=self.monitoring_interval)
        
        # New high-severity indicators
        new_high_severity = Indicator.objects.filter(
            created_at__gte=cutoff_time,
            severity__in=['high', 'critical']
        )
        
        for indicator in new_high_severity:
            alert = {
                'type': 'indicator_detected',
                'severity': indicator.severity,
                'title': f'High-Severity Indicator: {indicator.indicator_value}',
                'description': f'{indicator.get_indicator_type_display()}: {indicator.description}',
                'related_entity_id': str(indicator.related_entity.id) if indicator.related_entity else None
            }
            self.alert_manager.create_alert(**alert)
    
    def monitor_pattern_formation(self):
        """Monitor for new patterns or pattern escalations"""
        
        cutoff_time = timezone.now() - timedelta(seconds=self.monitoring_interval)
        
        # New critical patterns
        new_critical = Pattern.objects.filter(
            created_at__gte=cutoff_time,
            risk_assessment='critical'
        )
        
        for pattern in new_critical:
            alert = {
                'type': 'pattern_detected',
                'severity': 'critical',
                'title': f'Critical Pattern Detected: {pattern.name}',
                'description': f'{pattern.get_pattern_type_display()} with {pattern.size} entities. Risk: {pattern.risk_assessment}',
                'related_entity_id': None
            }
            self.alert_manager.create_alert(**alert)
    
    def check_threshold_breaches(self):
        """Check for threshold violations"""
        
        # Entities with too many high-risk relationships
        high_relationship_entities = Entity.objects.filter(
            threat_level__in=['critical', 'high']
        )
        
        for entity in high_relationship_entities:
            rel_count = entity.outgoing_relationships.count() + entity.incoming_relationships.count()
            
            if rel_count > 20:  # Threshold
                alert = {
                    'type': 'threshold_breach',
                    'severity': 'high',
                    'title': f'Threshold Breach: {entity.name}',
                    'description': f'Entity has {rel_count} relationships (threshold: 20)',
                    'related_entity_id': str(entity.id)
                }
                self.alert_manager.create_alert(**alert)


# Celery Tasks
@shared_task
def monitor_all_entities():
    """Celery task to continuously monitor entities"""
    try:
        engine = MonitoringEngine()
        engine.monitor_entity_changes()
    except Exception as e:
        logger.error(f"Entity monitoring error: {e}")


@shared_task
def monitor_all_indicators():
    """Celery task to monitor indicators"""
    try:
        engine = MonitoringEngine()
        engine.monitor_indicator_activity()
    except Exception as e:
        logger.error(f"Indicator monitoring error: {e}")


@shared_task
def monitor_all_patterns():
    """Celery task to monitor patterns"""
    try:
        engine = MonitoringEngine()
        engine.monitor_pattern_formation()
    except Exception as e:
        logger.error(f"Pattern monitoring error: {e}")


@shared_task
def check_threshold_breaches():
    """Celery task to check thresholds"""
    try:
        engine = MonitoringEngine()
        engine.check_threshold_breaches()
    except Exception as e:
        logger.error(f"Threshold check error: {e}")


# Signal handlers for real-time alerts
@receiver(post_save, sender=Indicator)
def indicator_created_alert(sender, instance, created, **kwargs):
    """Alert when high-severity indicator is created"""
    if created and instance.severity in ['high', 'critical']:
        alert_manager = AlertManager()
        alert_manager.create_alert(
            alert_type='indicator_created',
            severity=instance.severity,
            title=f'New {instance.severity.capitalize()} Indicator: {instance.indicator_value}',
            description=f'{instance.get_indicator_type_display()}: {instance.description}',
            related_entity_id=str(instance.related_entity.id) if instance.related_entity else None
        )


@receiver(post_save, sender=Pattern)
def pattern_created_alert(sender, instance, created, **kwargs):
    """Alert when critical pattern is detected"""
    if created and instance.risk_assessment == 'critical':
        alert_manager = AlertManager()
        alert_manager.create_alert(
            alert_type='pattern_created',
            severity='critical',
            title=f'Critical Pattern Detected: {instance.name}',
            description=f'{instance.get_pattern_type_display()} pattern involving {instance.size} entities',
            metadata={'pattern_id': str(instance.id)}
        )
