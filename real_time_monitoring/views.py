from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from real_time_monitoring.monitoring import AlertManager, MonitoringEngine
import logging

logger = logging.getLogger(__name__)


class CreateAlertView(APIView):
    """API endpoint for creating alerts"""
    
    def post(self, request):
        """Create a custom alert"""
        try:
            alert_manager = AlertManager()
            
            alert = alert_manager.create_alert(
                alert_type=request.data.get('alert_type', 'custom'),
                severity=request.data.get('severity', 'medium'),
                title=request.data.get('title'),
                description=request.data.get('description'),
                related_entity_id=request.data.get('entity_id'),
                metadata=request.data.get('metadata')
            )
            
            return Response({
                'status': 'success',
                'alert': alert
            })
        except Exception as e:
            logger.error(f"Alert creation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class MonitoringStatusView(APIView):
    """API endpoint for monitoring status"""
    
    def post(self, request):
        """Run monitoring checks and return status"""
        try:
            engine = MonitoringEngine()
            
            # Run all monitoring checks
            engine.monitor_entity_changes()
            engine.monitor_indicator_activity()
            engine.monitor_pattern_formation()
            engine.check_threshold_breaches()
            
            return Response({
                'status': 'success',
                'message': 'Monitoring checks completed'
            })
        except Exception as e:
            logger.error(f"Monitoring error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
