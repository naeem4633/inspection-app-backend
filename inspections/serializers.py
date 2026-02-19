from rest_framework import serializers
from django.utils import timezone
from .models import Inspection, InspectionResponse
from templates_app.serializers import ChecklistItemSerializer
from properties.serializers import PropertySerializer, AreaSerializer
from inspectors.serializers import InspectorSerializer
from templates_app.serializers import InspectionTemplateSerializer


class InspectionResponseSerializer(serializers.ModelSerializer):
    checklist_item_detail = ChecklistItemSerializer(source='checklist_item', read_only=True)

    class Meta:
        model = InspectionResponse
        fields = ['id', 'checklist_item', 'checklist_item_detail', 'status', 'is_critical', 'notes', 'photo', 'photo_timestamp']

    def update(self, instance, validated_data):
        if 'photo' in validated_data and validated_data['photo']:
            validated_data['photo_timestamp'] = timezone.now()
        return super().update(instance, validated_data)


class InspectionListSerializer(serializers.ModelSerializer):
    property_name = serializers.CharField(source='property.name', read_only=True)
    area_name = serializers.CharField(source='area.name', read_only=True)
    inspector_name = serializers.CharField(source='inspector.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    response_count = serializers.SerializerMethodField()
    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Inspection
        fields = [
            'id', 'property', 'property_name', 'area', 'area_name',
            'inspector', 'inspector_name', 'template', 'template_name',
            'status', 'rating', 'notes', 'started_at', 'completed_at',
            'response_count', 'total_items', 'parent_inspection'
        ]

    def get_response_count(self, obj):
        return obj.responses.exclude(status=None).count()

    def get_total_items(self, obj):
        return obj.template.items.count()


class InspectionDetailSerializer(serializers.ModelSerializer):
    property_detail = PropertySerializer(source='property', read_only=True)
    area_detail = AreaSerializer(source='area', read_only=True)
    inspector_detail = InspectorSerializer(source='inspector', read_only=True)
    template_detail = InspectionTemplateSerializer(source='template', read_only=True)
    responses = InspectionResponseSerializer(many=True, read_only=True)

    class Meta:
        model = Inspection
        fields = [
            'id', 'property', 'property_detail', 'area', 'area_detail',
            'inspector', 'inspector_detail', 'template', 'template_detail',
            'status', 'rating', 'notes', 'signature', 'started_at', 'completed_at',
            'responses', 'parent_inspection'
        ]


class InspectionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inspection
        fields = ['id', 'property', 'area', 'inspector', 'template', 'parent_inspection']

    def create(self, validated_data):
        from templates_app.models import ChecklistItem
        inspection = super().create(validated_data)
        items = ChecklistItem.objects.filter(template=inspection.template)
        InspectionResponse.objects.bulk_create([
            InspectionResponse(inspection=inspection, checklist_item=item)
            for item in items
        ])
        return inspection


class InspectionUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inspection
        fields = ['status', 'rating', 'notes', 'signature', 'completed_at']