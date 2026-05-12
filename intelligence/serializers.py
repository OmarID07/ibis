from rest_framework import serializers
from .models import DataSource, Entity, Relationship, Pattern, Indicator, AnalysisReport


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = '__all__'


class EntitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Entity
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'first_seen', 'last_seen')


class RelationshipSerializer(serializers.ModelSerializer):
    source_entity_name = serializers.CharField(source='source_entity.name', read_only=True)
    target_entity_name = serializers.CharField(source='target_entity.name', read_only=True)
    
    class Meta:
        model = Relationship
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')


class PatternSerializer(serializers.ModelSerializer):
    entity_count = serializers.SerializerMethodField()
    relationship_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Pattern
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'first_detected', 'last_updated')
    
    def get_entity_count(self, obj):
        return obj.entities.count()
    
    def get_relationship_count(self, obj):
        return obj.relationships.count()


class IndicatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Indicator
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'first_seen', 'last_seen')


class AnalysisReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisReport
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at')
