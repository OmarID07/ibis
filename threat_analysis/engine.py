"""
Threat Analysis Engine - Anomaly detection and threat intelligence
Uses ML/AI for pattern recognition, threat scoring, and risk assessment
"""
import logging
import numpy as np
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from sklearn.cluster import DBSCAN
import pandas as pd
from django.utils import timezone
from django.db.models import Count, Q
from intelligence.models import Entity, Indicator, Pattern
import statistics

logger = logging.getLogger(__name__)


class ThreatAnalysisEngine:
    """
    ML-powered engine for threat detection and risk assessment
    Performs anomaly detection, behavioral analysis, and threat scoring
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.iso_forest = IsolationForest(contamination=0.1, random_state=42)
        self.anomaly_threshold = -0.5
    
    def analyze_entity_threat_level(self, entity: Entity) -> Tuple[str, float]:
        """
        Calculate threat level for an entity
        Returns (threat_level, score)
        """
        features = self._extract_entity_features(entity)
        threat_score = self._calculate_threat_score(features)
        
        threat_level = self._score_to_threat_level(threat_score)
        
        return threat_level, threat_score
    
    def _extract_entity_features(self, entity: Entity) -> Dict[str, Any]:
        """Extract ML features from an entity"""
        
        # Network features
        relationship_count = entity.outgoing_relationships.count() + entity.incoming_relationships.count()
        
        # Source features
        source_count = entity.sources.count()
        source_diversity = len(set(s.source_type for s in entity.sources.all()))
        
        # Temporal features
        days_active = (timezone.now() - entity.first_seen).days + 1
        recent_activity = (timezone.now() - entity.last_seen).days
        
        # Attribution features
        confidence_score = entity.confidence_score
        is_flagged = int(entity.is_flagged)
        
        # Pattern involvement
        pattern_count = entity.patterns.count()
        high_risk_patterns = entity.patterns.filter(risk_assessment='critical').count()
        
        # Indicator features
        indicators = Indicator.objects.filter(related_entity=entity)
        indicator_count = indicators.count()
        high_severity_indicators = indicators.filter(severity__in=['high', 'critical']).count()
        
        return {
            'relationship_count': relationship_count,
            'source_count': source_count,
            'source_diversity': source_diversity,
            'days_active': days_active,
            'recent_activity_days': recent_activity,
            'confidence_score': confidence_score,
            'is_flagged': is_flagged,
            'pattern_involvement': pattern_count,
            'high_risk_patterns': high_risk_patterns,
            'indicator_count': indicator_count,
            'high_severity_indicators': high_severity_indicators,
        }
    
    def _calculate_threat_score(self, features: Dict[str, Any]) -> float:
        """Calculate normalized threat score (0-1)"""
        
        weights = {
            'relationship_count': 0.15,
            'source_diversity': 0.1,
            'is_flagged': 0.2,
            'pattern_involvement': 0.15,
            'high_risk_patterns': 0.15,
            'high_severity_indicators': 0.25,
        }
        
        score = 0.0
        
        # Relationships: more connections = higher threat
        rel_score = min(features['relationship_count'] / 20, 1.0)  # Max 20 relationships
        score += rel_score * weights['relationship_count']
        
        # Source diversity: diverse sources = higher confidence in threat
        source_score = features['source_diversity'] / 10  # Max 10 different sources
        score += source_score * weights['source_diversity']
        
        # Flagged entities are threats
        score += features['is_flagged'] * weights['is_flagged']
        
        # Pattern involvement
        pattern_score = min(features['pattern_involvement'] / 10, 1.0)
        score += pattern_score * weights['pattern_involvement']
        
        # High risk patterns
        high_risk_score = min(features['high_risk_patterns'] * 0.3, 1.0)
        score += high_risk_score * weights['high_risk_patterns']
        
        # High severity indicators
        indicator_score = min(features['high_severity_indicators'] / 5, 1.0)
        score += indicator_score * weights['high_severity_indicators']
        
        return min(score, 1.0)
    
    def _score_to_threat_level(self, score: float) -> str:
        """Convert threat score to threat level"""
        if score >= 0.8:
            return 'critical'
        elif score >= 0.6:
            return 'high'
        elif score >= 0.4:
            return 'medium'
        return 'low'
    
    def detect_anomalies(self, entity_ids: List = None) -> List[Dict[str, Any]]:
        """
        Detect anomalous entities using Isolation Forest
        Returns list of anomalies with explanations
        """
        if entity_ids:
            entities = Entity.objects.filter(id__in=entity_ids)
        else:
            entities = Entity.objects.all()
        
        # Extract features for all entities
        features_list = []
        entity_map = {}
        
        feature_names = [
            'relationship_count', 'source_count', 'source_diversity',
            'days_active', 'recent_activity_days', 'confidence_score',
            'is_flagged', 'pattern_involvement', 'high_risk_patterns',
            'indicator_count', 'high_severity_indicators'
        ]
        
        for entity in entities:
            features = self._extract_entity_features(entity)
            feature_values = [features.get(name, 0) for name in feature_names]
            features_list.append(feature_values)
            entity_map[len(features_list) - 1] = entity
        
        if len(features_list) < 10:
            return []  # Need minimum data for anomaly detection
        
        # Scale features
        X = np.array(features_list)
        X_scaled = self.scaler.fit_transform(X)
        
        # Detect anomalies
        anomaly_scores = self.iso_forest.fit_predict(X_scaled)
        decision_scores = self.iso_forest.score_samples(X_scaled)
        
        anomalies = []
        for idx, (score, decision) in enumerate(zip(anomaly_scores, decision_scores)):
            if score == -1 and decision < self.anomaly_threshold:
                entity = entity_map[idx]
                features = self._extract_entity_features(entity)
                
                anomalies.append({
                    'entity_id': str(entity.id),
                    'entity_name': entity.name,
                    'anomaly_score': float(decision),
                    'anomaly_reason': self._explain_anomaly(features),
                    'severity': self._score_to_threat_level(abs(decision))
                })
        
        return sorted(anomalies, key=lambda x: x['anomaly_score'])
    
    def _explain_anomaly(self, features: Dict[str, Any]) -> str:
        """Generate human-readable explanation for anomaly"""
        reasons = []
        
        if features['relationship_count'] > 30:
            reasons.append("Unusual number of relationships")
        if features['source_diversity'] > 8:
            reasons.append("High source diversity")
        if features['is_flagged']:
            reasons.append("Flagged entity")
        if features['high_risk_patterns'] > 3:
            reasons.append("Multiple high-risk pattern involvement")
        if features['high_severity_indicators'] > 5:
            reasons.append("Multiple high-severity indicators")
        
        return "; ".join(reasons) if reasons else "Unusual behavioral signature"
    
    def detect_behavioral_patterns(self, time_window_days: int = 30) -> List[Dict[str, Any]]:
        """
        Detect unusual behavioral patterns over time
        Identifies sudden changes in activity, new connections, etc.
        """
        patterns = []
        cutoff_date = timezone.now() - timedelta(days=time_window_days)
        
        # Entities with recent relationship changes
        recent_entities = Entity.objects.filter(last_seen__gte=cutoff_date)
        
        for entity in recent_entities:
            behavior = self._analyze_entity_behavior(entity, time_window_days)
            if behavior['anomaly_score'] > 0.6:
                patterns.append(behavior)
        
        return sorted(patterns, key=lambda x: x['anomaly_score'], reverse=True)
    
    def _analyze_entity_behavior(self, entity: Entity, days: int) -> Dict[str, Any]:
        """Analyze behavioral changes for an entity"""
        cutoff_date = timezone.now() - timedelta(days=days)
        
        # New relationships
        new_relationships = entity.outgoing_relationships.filter(created_at__gte=cutoff_date).count()
        
        # Activity frequency
        recent_activity = (timezone.now() - entity.last_seen).days
        older_time = (entity.last_seen - entity.first_seen).days
        
        activity_change = 0
        if older_time > 0:
            activity_change = recent_activity / max(older_time, 1)
        
        # New pattern involvement
        new_patterns = entity.patterns.filter(created_at__gte=cutoff_date).count()
        
        # Calculate anomaly score
        anomaly_score = 0.3 * min(new_relationships / 10, 1.0) + \
                       0.3 * abs(1 - activity_change) + \
                       0.4 * min(new_patterns / 5, 1.0)
        
        return {
            'entity_id': str(entity.id),
            'entity_name': entity.name,
            'new_relationships': new_relationships,
            'activity_change_ratio': activity_change,
            'new_patterns': new_patterns,
            'anomaly_score': min(anomaly_score, 1.0),
            'behavior_change': self._describe_behavior_change(activity_change, new_relationships, new_patterns)
        }
    
    def _describe_behavior_change(self, activity_change: float, new_rels: int, new_patterns: int) -> str:
        """Describe behavioral changes"""
        changes = []
        
        if activity_change > 2:
            changes.append("Increased recent activity")
        elif activity_change < 0.5:
            changes.append("Decreased recent activity")
        
        if new_rels > 5:
            changes.append(f"Formed {new_rels} new relationships")
        
        if new_patterns > 2:
            changes.append(f"Involved in {new_patterns} new patterns")
        
        return "; ".join(changes) if changes else "Stable behavior"
    
    def calculate_risk_network(self, central_entity: Entity, depth: int = 2) -> Dict[str, Any]:
        """
        Calculate risk propagation through network
        Identifies how threat spreads through connections
        """
        visited = set()
        risk_map = {}
        queue = [(central_entity, 0, 1.0)]  # (entity, depth, inherited_risk)
        
        while queue:
            entity, current_depth, inherited_risk = queue.pop(0)
            
            if entity.id in visited or current_depth > depth:
                continue
            
            visited.add(entity.id)
            
            # Calculate entity's own threat score
            _, threat_score = self.analyze_entity_threat_level(entity)
            
            # Combined risk: entity's threat + inherited from source
            combined_risk = max(threat_score, inherited_risk * 0.7)
            
            risk_map[str(entity.id)] = {
                'entity_name': entity.name,
                'threat_score': threat_score,
                'inherited_risk': inherited_risk,
                'combined_risk': combined_risk,
                'depth': current_depth
            }
            
            # Add connected entities to queue
            outgoing = entity.outgoing_relationships.all()
            for rel in outgoing:
                if rel.target_entity.id not in visited:
                    # Risk decreases with relationship strength
                    risk_factor = combined_risk * rel.confidence_score
                    queue.append((rel.target_entity, current_depth + 1, risk_factor))
        
        return {
            'central_entity': str(central_entity.id),
            'risk_map': risk_map,
            'total_risk_spread': sum(r['combined_risk'] for r in risk_map.values()),
            'network_size': len(risk_map)
        }
    
    def generate_threat_report(self, entity_id: str) -> Dict[str, Any]:
        """Generate comprehensive threat report for an entity"""
        try:
            entity = Entity.objects.get(id=entity_id)
        except Entity.DoesNotExist:
            return {'error': 'Entity not found'}
        
        threat_level, threat_score = self.analyze_entity_threat_level(entity)
        risk_network = self.calculate_risk_network(entity, depth=2)
        
        # Related indicators
        indicators = Indicator.objects.filter(related_entity=entity)
        high_severity = indicators.filter(severity__in=['high', 'critical']).count()
        
        # Related patterns
        patterns = entity.patterns.all()
        critical_patterns = patterns.filter(risk_assessment='critical')
        
        report = {
            'entity': {
                'id': str(entity.id),
                'name': entity.name,
                'type': entity.get_entity_type_display(),
                'classification': entity.get_classification_display(),
            },
            'threat_assessment': {
                'threat_level': threat_level,
                'threat_score': threat_score,
                'confidence': entity.confidence_score,
                'flagged': entity.is_flagged,
            },
            'network_analysis': {
                'total_relationships': entity.outgoing_relationships.count() + entity.incoming_relationships.count(),
                'risk_network': risk_network,
            },
            'indicators': {
                'total_count': indicators.count(),
                'high_severity_count': high_severity,
                'indicators': list(indicators.values('indicator_value', 'indicator_type', 'severity'))
            },
            'patterns': {
                'total_patterns': patterns.count(),
                'critical_patterns': critical_patterns.count(),
            },
            'sources': {
                'source_types': list(entity.sources.values_list('source_type', flat=True).distinct()),
                'source_count': entity.sources.count(),
            },
            'recommendations': self._generate_recommendations(threat_score, threat_level, indicators.count())
        }
        
        return report
    
    def _generate_recommendations(self, threat_score: float, threat_level: str, indicator_count: int) -> List[str]:
        """Generate actionable recommendations based on threat assessment"""
        recommendations = []
        
        if threat_level == 'critical':
            recommendations.append("URGENT: Immediate escalation to threat response team required")
            recommendations.append("Implement enhanced monitoring of all associated entities")
            recommendations.append("Activate incident response procedures")
        elif threat_level == 'high':
            recommendations.append("Increase monitoring frequency and depth")
            recommendations.append("Review all related indicators for false positives")
            recommendations.append("Consider targeted investigation")
        
        if indicator_count > 5:
            recommendations.append("Cross-reference indicators with threat intelligence databases")
        
        if threat_score > 0.7:
            recommendations.append("Conduct deep network analysis to identify propagation paths")
        
        recommendations.append("Share findings with relevant stakeholders")
        
        return recommendations
