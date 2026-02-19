from rest_framework import serializers
from .models import InspectionTemplate, ChecklistItem


class ChecklistItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChecklistItem
        fields = ['id', 'label', 'category', 'order', 'template']


class InspectionTemplateSerializer(serializers.ModelSerializer):
    items = ChecklistItemSerializer(many=True, read_only=True)

    class Meta:
        model = InspectionTemplate
        fields = ['id', 'name', 'is_active', 'created_at', 'items']