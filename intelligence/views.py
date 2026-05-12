from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from django.shortcuts import render
from .models import Entity, Pattern, Indicator, AnalysisReport
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .serializers import EntitySerializer, PatternSerializer, IndicatorSerializer


class EntityViewSet(viewsets.ModelViewSet):
    """
    API ViewSet for Entity management
    Supports search, filtering, relationship mapping
    """
    queryset = Entity.objects.all()
    serializer_class = EntitySerializer
    
    def get_queryset(self):
        queryset = Entity.objects.all()
        
        # Filter by entity type
        entity_type = self.request.query_params.get('type')
        if entity_type:
            queryset = queryset.filter(entity_type=entity_type)
        
        # Filter by threat level
        threat_level = self.request.query_params.get('threat_level')
        if threat_level:
            queryset = queryset.filter(threat_level=threat_level)
        
        # Search by name
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)
        
        return queryset
    
    @action(detail=True, methods=['get'])
    def relationships(self, request, pk=None):
        """Get all relationships for an entity"""
        entity = self.get_object()
        outgoing = entity.outgoing_relationships.all()
        incoming = entity.incoming_relationships.all()
        return Response({
            'outgoing': str(outgoing),
            'incoming': str(incoming)
        })
    
    @action(detail=False, methods=['post'])
    def batch_create(self, request):
        """Create multiple entities at once"""
        entities_data = request.data.get('entities', [])
        created = []
        for entity_data in entities_data:
            serializer = self.get_serializer(data=entity_data)
            if serializer.is_valid():
                serializer.save(created_by=request.user)
                created.append(serializer.data)
        return Response({'created': created})


class PatternViewSet(viewsets.ModelViewSet):
    """
    API ViewSet for Pattern management
    Supports network analysis, temporal patterns, behavioral signatures
    """
    queryset = Pattern.objects.all().prefetch_related('entities', 'relationships')
    serializer_class = PatternSerializer
    
    def get_queryset(self):
        queryset = Pattern.objects.all()
        
        # Filter by pattern type
        pattern_type = self.request.query_params.get('type')
        if pattern_type:
            queryset = queryset.filter(pattern_type=pattern_type)
        
        # Filter by risk level
        risk = self.request.query_params.get('risk')
        if risk:
            queryset = queryset.filter(risk_assessment=risk)
        
        # Sort by significance
        queryset = queryset.order_by('-significance_score')
        
        return queryset
    
    @action(detail=True, methods=['get'])
    def network_stats(self, request, pk=None):
        """Get network statistics for a pattern"""
        pattern = self.get_object()
        stats = {
            'entity_count': pattern.entities.count(),
            'relationship_count': pattern.relationships.count(),
            'density': pattern.density,
            'risk_level': pattern.risk_assessment,
            'centrality': pattern.centrality_measures
        }
        return Response(stats)


def entity_network_view(request):
    """Render entity network visualization"""
    entities = Entity.objects.all()
    context = {'entities': entities}
    return render(request, 'intelligence/network.html', context)
