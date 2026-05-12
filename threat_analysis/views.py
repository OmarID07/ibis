from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView
from django.utils.decorators import method_decorator
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from threat_analysis.engine import ThreatAnalysisEngine
from intelligence.models import Entity
import logging

logger = logging.getLogger(__name__)


class AnomalyDetectionView(APIView):
    """API endpoint for anomaly detection"""
    
    def post(self, request):
        """
        Detect anomalies in entities
        Optional: entity_ids filter
        """
        try:
            entity_ids = request.data.get('entity_ids')
            engine = ThreatAnalysisEngine()
            
            anomalies = engine.detect_anomalies(entity_ids)
            
            return Response({
                'status': 'success',
                'anomalies_detected': len(anomalies),
                'anomalies': anomalies
            })
        except Exception as e:
            logger.error(f"Anomaly detection error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class BehaviorAnalysisView(APIView):
    """API endpoint for behavioral pattern detection"""
    
    def post(self, request):
        """
        Detect behavioral changes and unusual patterns
        Optional: time_window_days (default 30)
        """
        try:
            time_window = request.data.get('time_window_days', 30)
            engine = ThreatAnalysisEngine()
            
            patterns = engine.detect_behavioral_patterns(time_window)
            
            return Response({
                'status': 'success',
                'patterns_detected': len(patterns),
                'time_window_days': time_window,
                'patterns': patterns
            })
        except Exception as e:
            logger.error(f"Behavior analysis error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class ThreatReportView(APIView):
    """API endpoint for generating threat reports"""
    
    def get(self, request, entity_id):
        """Generate comprehensive threat report for entity"""
        try:
            engine = ThreatAnalysisEngine()
            report = engine.generate_threat_report(entity_id)
            
            if 'error' in report:
                return Response(report, status=status.HTTP_404_NOT_FOUND)
            
            return Response({
                'status': 'success',
                'report': report
            })
        except Exception as e:
            logger.error(f"Threat report error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class EntityThreatScoreView(APIView):
    """API endpoint for calculating entity threat scores"""
    
    def get(self, request, entity_id):
        """Get threat level and score for entity"""
        try:
            entity = Entity.objects.get(id=entity_id)
            engine = ThreatAnalysisEngine()
            
            threat_level, threat_score = engine.analyze_entity_threat_level(entity)
            
            return Response({
                'status': 'success',
                'entity_id': str(entity.id),
                'entity_name': entity.name,
                'threat_level': threat_level,
                'threat_score': threat_score
            })
        except Entity.DoesNotExist:
            return Response(
                {'error': 'Entity not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Threat score error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


# HTML Views for Dashboard Display

@login_required
def dashboard_view(request):
    """Threat Analysis Dashboard - displays anomalies, patterns, and reports"""
    context = {
        'page_title': 'Threat Analysis Dashboard',
        'description': 'Real-time Anomaly Detection & Threat Assessment',
    }
    return render(request, 'threat_analysis/dashboard.html', context)


@login_required
def anomaly_details_view(request):
    """Display detailed anomaly information"""
    try:
        engine = ThreatAnalysisEngine()
        anomalies = engine.detect_anomalies()
        
        context = {
            'anomalies': anomalies,
            'page_title': 'Anomaly Details',
        }
        return render(request, 'threat_analysis/anomaly_details.html', context)
    except Exception as e:
        logger.error(f"Error loading anomaly details: {e}")
        context = {'error': str(e)}
        return render(request, 'threat_analysis/error.html', context, status=500)


@login_required
def threat_report_detail_view(request, entity_id):
    """Display detailed threat report for an entity"""
    try:
        entity = Entity.objects.get(id=entity_id)
        engine = ThreatAnalysisEngine()
        report = engine.generate_threat_report(entity_id)
        threat_level, threat_score = engine.analyze_entity_threat_level(entity)
        
        context = {
            'entity': entity,
            'report': report,
            'threat_level': threat_level,
            'threat_score': threat_score,
            'page_title': f'Threat Report - {entity.name}',
        }
        return render(request, 'threat_analysis/threat_report_detail.html', context)
    except Entity.DoesNotExist:
        logger.warning(f"Entity {entity_id} not found")
        context = {'error': 'Entity not found'}
        return render(request, 'threat_analysis/error.html', context, status=404)
    except Exception as e:
        logger.error(f"Error loading threat report: {e}")
        context = {'error': str(e)}
        return render(request, 'threat_analysis/error.html', context, status=500)
