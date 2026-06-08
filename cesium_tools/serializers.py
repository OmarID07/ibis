from rest_framework import serializers
from rest_framework import serializers
from .models import TerrainLayer, Asset3D, AnalysisResult

class TerrainLayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = TerrainLayer
        fields = '__all__'

class Asset3DSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset3D
        fields = '__all__'

class AnalysisResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisResult
        fields = '__all__'

from rest_framework import serializers
from .models import Annotation

class AnnotationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Annotation
        fields = '__all__'