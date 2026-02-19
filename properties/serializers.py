from rest_framework import serializers
from .models import Property, Area


class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = ['id', 'name', 'property']


class PropertySerializer(serializers.ModelSerializer):
    areas = AreaSerializer(many=True, read_only=True)

    class Meta:
        model = Property
        fields = ['id', 'name', 'address', 'created_at', 'areas']