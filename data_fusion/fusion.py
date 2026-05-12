"""
Data Fusion Engine - Integrates multi-source intelligence data
Combines OSINT, signals, imagery, geospatial, and other intelligence streams
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import networkx as nx
import pandas as pd
from django.utils import timezone
from intelligence.models import Entity, Relationship, DataSource, Pattern, Indicator

logger = logging.getLogger(__name__)


class DataFusionEngine:
    """
    Central engine for fusing multi-source intelligence data
    Handles data ingestion, correlation, and deduplication
    """
    
    def __init__(self):
        self.correlation_threshold = 0.7
        self.logger = logger
    
    def ingest_data(self, source: DataSource, data: Dict[str, Any]) -> List[Entity]:
        """
        Ingest data from external source and create/update entities
        Supports OSINT, SIGINT, IMINT, HUMINT, etc.
        """
        entities_created = []
        
        if source.source_type == 'osint':
            entities = self._process_osint_data(data)
        elif source.source_type == 'imagery':
            entities = self._process_imagery_data(data)
        elif source.source_type == 'social':
            entities = self._process_social_media_data(data)
        elif source.source_type == 'sigint':
            entities = self._process_signals_data(data)
        else:
            entities = self._process_generic_data(data)
        
        for entity_data in entities:
            entity, created = self._deduplicate_entity(entity_data, source)
            if created:
                entities_created.append(entity)
        
        # Update data source sync time
        source.last_sync = timezone.now()
        source.status = 'active'
        source.save()
        
        return entities_created
    
    def _process_osint_data(self, data: Dict) -> List[Dict]:
        """Process Open Source Intelligence data"""
        entities = []
        
        # Extract people, organizations, locations from structured data
        for person in data.get('people', []):
            entities.append({
                'name': person.get('name'),
                'entity_type': 'person',
                'description': person.get('bio'),
                'attributes': person,
                'identifiers': {
                    'username': person.get('username'),
                    'email': person.get('email'),
                }
            })
        
        for org in data.get('organizations', []):
            entities.append({
                'name': org.get('name'),
                'entity_type': 'organization',
                'description': org.get('description'),
                'location_name': org.get('location'),
                'attributes': org
            })
        
        return entities
    
    def _process_imagery_data(self, data: Dict) -> List[Dict]:
        """Process Imagery Intelligence (IMINT) data"""
        entities = []
        
        # Extract objects, facilities, vehicles from image analysis
        for detection in data.get('detections', []):
            entities.append({
                'name': f"{detection.get('label')} at {data.get('location')}",
                'entity_type': 'object',
                'location_name': data.get('location'),
                'latitude': data.get('latitude'),
                'longitude': data.get('longitude'),
                'attributes': {
                    'detection_confidence': detection.get('confidence'),
                    'image_timestamp': data.get('timestamp'),
                    'object_type': detection.get('label')
                }
            })
        
        return entities
    
    def _process_social_media_data(self, data: Dict) -> List[Dict]:
        """Process social media data"""
        entities = []
        
        for post in data.get('posts', []):
            # Create entity for poster
            entities.append({
                'name': post.get('author'),
                'entity_type': 'person',
                'description': f"Social media user: {post.get('platform')}",
                'attributes': {
                    'platform': post.get('platform'),
                    'followers': post.get('followers'),
                    'post_content': post.get('content')[:100]  # First 100 chars
                }
            })
        
        return entities
    
    def _process_signals_data(self, data: Dict) -> List[Dict]:
        """Process Signals Intelligence (SIGINT) data"""
        entities = []
        
        for signal in data.get('signals', []):
            entities.append({
                'name': f"Signal: {signal.get('type')}",
                'entity_type': 'communication',
                'description': signal.get('description'),
                'attributes': {
                    'frequency': signal.get('frequency'),
                    'origin': signal.get('origin'),
                    'destination': signal.get('destination'),
                    'timestamp': signal.get('timestamp')
                }
            })
        
        return entities
    
    def _process_generic_data(self, data: Dict) -> List[Dict]:
        """Process generic data structures"""
        entities = []
        
        for item in data.get('items', []):
            entities.append({
                'name': item.get('name', 'Unknown'),
                'entity_type': item.get('type', 'other'),
                'description': item.get('description'),
                'attributes': item
            })
        
        return entities
    
    def _deduplicate_entity(self, entity_data: Dict, source: DataSource):
        """
        Deduplicate entity by comparing against existing entities
        Returns (entity, created) tuple
        """
        # Check for exact name match
        try:
            entity = Entity.objects.get(
                name=entity_data['name'],
                entity_type=entity_data['entity_type']
            )
            entity.sources.add(source)
            return entity, False
        except Entity.DoesNotExist:
            pass
        
        # Create new entity if not found
        entity = Entity.objects.create(
            name=entity_data['name'],
            entity_type=entity_data['entity_type'],
            description=entity_data.get('description', ''),
            latitude=entity_data.get('latitude'),
            longitude=entity_data.get('longitude'),
            location_name=entity_data.get('location_name', ''),
            attributes=entity_data.get('attributes', {}),
            identifiers=entity_data.get('identifiers', {}),
            confidence_score=entity_data.get('confidence_score', 0.7)
        )
        entity.sources.add(source)
        
        return entity, True
    
    def correlate_entities(self, entities: List[Entity]) -> List[Relationship]:
        """
        Correlate entities to find relationships
        Uses entity attributes, location, temporal data
        """
        relationships_created = []
        
        for i, entity1 in enumerate(entities):
            for entity2 in entities[i+1:]:
                # Skip if same entity
                if entity1.id == entity2.id:
                    continue
                
                # Check for relationships
                relationship_data = self._find_relationship(entity1, entity2)
                
                if relationship_data and relationship_data['score'] > self.correlation_threshold:
                    try:
                        relationship = Relationship.objects.create(
                            source_entity=entity1,
                            target_entity=entity2,
                            relationship_type=relationship_data['type'],
                            confidence_score=relationship_data['score'],
                            description=relationship_data.get('reason', ''),
                            strength=self._score_to_strength(relationship_data['score'])
                        )
                        # Add common sources
                        common_sources = entity1.sources.filter(id__in=entity2.sources.all())
                        for source in common_sources:
                            relationship.sources.add(source)
                        
                        relationships_created.append(relationship)
                    except Exception as e:
                        logger.warning(f"Failed to create relationship: {e}")
        
        return relationships_created
    
    def _find_relationship(self, entity1: Entity, entity2: Entity) -> Dict[str, Any] | None:
        """
        Determine if two entities have a relationship
        Returns dict with relationship type and confidence score
        """
        
        # Co-location relationship
        if entity1.latitude and entity1.longitude and entity2.latitude and entity2.longitude:
            distance = self._calculate_distance(
                entity1.latitude, entity1.longitude,
                entity2.latitude, entity2.longitude
            )
            if distance < 1.0:  # Within 1 km
                return {
                    'type': 'located_at',
                    'score': 0.8,
                    'reason': f'Co-located within {distance:.2f} km'
                }
        
        # Shared attributes
        shared_attrs = self._find_shared_attributes(entity1, entity2)
        if shared_attrs:
            score = min(0.5 + len(shared_attrs) * 0.1, 0.95)
            return {
                'type': 'associated_with',
                'score': score,
                'reason': f'Shared attributes: {shared_attrs}'
            }
        
        # Same source relationship
        if entity1.sources.filter(id__in=entity2.sources.all()).exists():
            return {
                'type': 'related_to',
                'score': 0.6,
                'reason': 'Reported by same source'
            }
        
        return None
    
    def _calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates in km"""
        from math import radians, cos, sin, asin, sqrt
        
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        km = 6371 * c
        return km
    
    def _find_shared_attributes(self, entity1: Entity, entity2: Entity) -> List[str]:
        """Find shared attributes between entities"""
        shared = []
        attrs1 = set(entity1.attributes.keys())
        attrs2 = set(entity2.attributes.keys())
        
        common_keys = attrs1 & attrs2
        for key in common_keys:
            if entity1.attributes[key] == entity2.attributes[key]:
                shared.append(key)
        
        return shared
    
    def _score_to_strength(self, score: float) -> str:
        """Convert confidence score to strength rating"""
        if score > 0.8:
            return 'strong'
        elif score > 0.6:
            return 'moderate'
        return 'weak'
    
    def detect_patterns(self, relationship_data=None) -> List[Pattern]:
        """
        Detect patterns from entity relationships
        Identifies networks, clusters, and behavioral signatures
        """
        patterns_found = []
        
        # Build network graph
        G = nx.DiGraph()
        
        relationships = Relationship.objects.all()
        for rel in relationships:
            G.add_edge(rel.source_entity_id, rel.target_entity_id, 
                      weight=rel.confidence_score)
        
        # Find connected components (networks)
        for component in nx.weakly_connected_components(G):
            if len(component) > 1:  # Only patterns with 2+ entities
                pattern_data = self._analyze_component(component, G)
                if pattern_data:
                    pattern = self._create_pattern(pattern_data)
                    patterns_found.append(pattern)
        
        return patterns_found
    
    def _analyze_component(self, component: set, graph: nx.DiGraph) -> Dict[str, Any]:
        """Analyze a connected component to extract pattern information"""
        subgraph = graph.subgraph(component)
        
        # Calculate metrics
        density = nx.density(subgraph) if len(component) > 1 else 0
        entities = list(component)
        
        # Find central node
        centrality = nx.betweenness_centrality(subgraph)
        central_entity_id = max(centrality, key=centrality.get)
        
        return {
            'entity_ids': entities,
            'density': density,
            'size': len(entities),
            'central_entity_id': central_entity_id,
            'centrality_measures': centrality
        }
    
    def _create_pattern(self, pattern_data: Dict) -> Pattern:
        """Create a Pattern object from analysis data"""
        entities = Entity.objects.filter(id__in=pattern_data['entity_ids'])
        relationships = Relationship.objects.filter(
            source_entity__in=entities,
            target_entity__in=entities
        )
        
        # Determine pattern type and risk
        risk = 'high' if pattern_data['density'] > 0.5 else 'medium'
        pattern_type = 'network'
        
        pattern = Pattern.objects.create(
            name=f"Network Pattern ({pattern_data['size']} entities)",
            pattern_type=pattern_type,
            description=f"Detected network with {pattern_data['size']} entities",
            size=pattern_data['size'],
            density=pattern_data['density'],
            confidence_score=0.7,
            centrality_measures=pattern_data['centrality_measures'],
            risk_assessment=risk
        )
        
        pattern.entities.set(entities)
        pattern.relationships.set(relationships)
        
        return pattern


def sync_all_data_sources():
    """Task to sync all active data sources"""
    engine = DataFusionEngine()
    active_sources = DataSource.objects.filter(status='active')
    
    for source in active_sources:
        try:
            # This would call actual data source APIs
            # Placeholder for demonstration
            logger.info(f"Syncing from {source.name}")
        except Exception as e:
            logger.error(f"Error syncing {source.name}: {e}")
            source.status = 'error'
            source.save()
