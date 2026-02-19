from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Inspection, InspectionResponse
from .serializers import (
    InspectionListSerializer,
    InspectionDetailSerializer,
    InspectionCreateSerializer,
    InspectionUpdateSerializer,
    InspectionResponseSerializer,
)


class InspectionListCreateView(APIView):
    def get(self, request):
        queryset = Inspection.objects.select_related('property', 'area', 'inspector', 'template')

        property_id = request.query_params.get('property')
        inspector_id = request.query_params.get('inspector')
        status_filter = request.query_params.get('status')
        date = request.query_params.get('date')

        if property_id:
            queryset = queryset.filter(property_id=property_id)
        if inspector_id:
            queryset = queryset.filter(inspector_id=inspector_id)
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if date:
            queryset = queryset.filter(started_at__date=date)

        queryset = queryset.order_by('-started_at')
        serializer = InspectionListSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = InspectionCreateSerializer(data=request.data)
        if serializer.is_valid():
            inspection = serializer.save()
            return Response(InspectionDetailSerializer(inspection).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class InspectionDetailView(APIView):
    def get_object(self, pk):
        try:
            return Inspection.objects.select_related('property', 'area', 'inspector', 'template').get(pk=pk)
        except Inspection.DoesNotExist:
            return None

    def get(self, request, pk):
        inspection = self.get_object(pk)
        if not inspection:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(InspectionDetailSerializer(inspection).data)

    def patch(self, request, pk):
        inspection = self.get_object(pk)
        if not inspection:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

        data = request.data.copy()
        if data.get('status') == 'completed' and not inspection.completed_at:
            data['completed_at'] = timezone.now()

        serializer = InspectionUpdateSerializer(inspection, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(InspectionDetailSerializer(inspection).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        inspection = self.get_object(pk)
        if not inspection:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        inspection.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class InspectionResponseUpdateView(APIView):
    def patch(self, request, inspection_pk, item_pk):
        try:
            response = InspectionResponse.objects.get(
                inspection_id=inspection_pk,
                checklist_item_id=item_pk
            )
        except InspectionResponse.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = InspectionResponseSerializer(response, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class InspectionReportView(APIView):
    def get(self, request, pk):
        try:
            inspection = Inspection.objects.select_related(
                'property', 'area', 'inspector', 'template'
            ).prefetch_related('responses__checklist_item').get(pk=pk)
        except Inspection.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

        responses = inspection.responses.select_related('checklist_item').order_by('checklist_item__order')

        by_category = {}
        total = 0
        passed = 0
        failed = 0

        for r in responses:
            cat = r.checklist_item.category
            if cat not in by_category:
                by_category[cat] = []
            total += 1
            if r.status == 'yes':
                passed += 1
            elif r.status == 'no':
                failed += 1

            by_category[cat].append({
                'id': r.id,
                'label': r.checklist_item.label,
                'status': r.status,
                'notes': r.notes,
                'photo': request.build_absolute_uri(r.photo.url) if r.photo else None,
                'photo_timestamp': r.photo_timestamp,
            })

        return Response({
            'inspection': {
                'id': inspection.id,
                'property': inspection.property.name,
                'address': inspection.property.address,
                'area': inspection.area.name,
                'inspector': inspection.inspector.name,
                'template': inspection.template.name,
                'status': inspection.status,
                'started_at': inspection.started_at,
                'completed_at': inspection.completed_at,
                'notes': inspection.notes,
                'signature': inspection.signature,
            },
            'summary': {
                'total': total,
                'passed': passed,
                'failed': failed,
                'na': total - passed - failed,
                'pass_rate': round((passed / total * 100), 1) if total > 0 else 0,
            },
            'by_category': by_category,
        })