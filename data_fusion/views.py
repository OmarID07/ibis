from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from data_fusion.fusion import DataFusionEngine
from intelligence.models import DataSource, Entity, Pattern
import logging

logger = logging.getLogger(__name__)


class DataIngestionView(APIView):
    """API endpoint for ingesting data from external sources"""
    
    def post(self, request):
        """
        Ingest data from an external source
        Expects: source_id, data dict
        """
        source_id = request.data.get('source_id')
        data = request.data.get('data')
        
        try:
            source = DataSource.objects.get(id=source_id)
            engine = DataFusionEngine()
            
            entities = engine.ingest_data(source, data)
            
            return Response({
                'status': 'success',
                'entities_created': len(entities),
                'entities': [e.id for e in entities]
            })
        except DataSource.DoesNotExist:
            return Response(
                {'error': 'Data source not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Data ingestion error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class CorrelationView(APIView):
    """API endpoint for correlating entities"""
    
    def post(self, request):
        """
        Correlate entities to find relationships
        Expects: entity_ids (optional - if not provided, correlates all)
        """
        entity_ids = request.data.get('entity_ids')
        
        try:
            if entity_ids:
                entities = Entity.objects.filter(id__in=entity_ids)
            else:
                entities = Entity.objects.all()
            
            engine = DataFusionEngine()
            relationships = engine.correlate_entities(list(entities))
            
            return Response({
                'status': 'success',
                'relationships_found': len(relationships),
                'relationships': [r.id for r in relationships]
            })
        except Exception as e:
            logger.error(f"Correlation error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class PatternDetectionView(APIView):
    """API endpoint for detecting patterns"""
    
    def post(self, request):
        """
        Detect patterns from entity relationships
        """
        try:
            engine = DataFusionEngine()
            patterns = engine.detect_patterns()
            
            return Response({
                'status': 'success',
                'patterns_detected': len(patterns),
                'patterns': [p.id for p in patterns]
            })
        except Exception as e:
            logger.error(f"Pattern detection error: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required
def dashboard_view(request):
    """Data Fusion Dashboard"""
    try:
        from intelligence.models import DataSource, Entity, Pattern, Relationship
        context = {
            'page_title': 'Data Fusion Dashboard',
            'description': 'Multi-Source Intelligence Fusion & Correlation',
            'total_sources': DataSource.objects.count(),
            'active_sources': DataSource.objects.filter(status='active').count(),
            'total_entities': Entity.objects.count(),
            'total_relationships': Relationship.objects.count(),
            'total_patterns': Pattern.objects.count(),
            'recent_sources': DataSource.objects.order_by('-last_sync')[:5],
            'recent_patterns': Pattern.objects.order_by('-created_at')[:5],
        }
    except Exception as e:
        context = {'page_title': 'Data Fusion Dashboard', 'error': str(e)}
    return render(request, 'data_fusion/dashboard.html', context)