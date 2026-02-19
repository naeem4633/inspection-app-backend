from rest_framework.views import APIView
from rest_framework.response import Response
from inspections.models import Inspection, InspectionResponse
from properties.models import Property


class DashboardView(APIView):
    def get(self, request):
        total_inspections = Inspection.objects.count()
        completed = Inspection.objects.filter(status='completed').count()
        in_progress = Inspection.objects.filter(status='in_progress').count()

        pass_rate = 0
        if completed > 0:
            total_responses = InspectionResponse.objects.filter(
                inspection__status='completed'
            ).exclude(status=None).count()
            passed_responses = InspectionResponse.objects.filter(
                inspection__status='completed', status='yes'
            ).count()
            pass_rate = round((passed_responses / total_responses * 100), 1) if total_responses > 0 else 0

        recent_inspections = Inspection.objects.select_related(
            'property', 'area', 'inspector', 'template'
        ).prefetch_related('responses', 'template__items').order_by('-started_at')[:5]

        recent_data = []
        for i in recent_inspections:
            total_items = i.template.items.count()
            response_count = i.responses.exclude(status=None).count()
            recent_data.append({
                'id': i.id,
                'property_name': i.property.name,
                'area_name': i.area.name,
                'inspector_name': i.inspector.name,
                'status': i.status,
                'started_at': i.started_at,
                'response_count': response_count,
                'total_items': total_items,
            })

        property_summary = []
        for prop in Property.objects.all():
            prop_inspections = Inspection.objects.filter(property=prop)
            property_summary.append({
                'id': prop.id,
                'name': prop.name,
                'total_inspections': prop_inspections.count(),
                'completed': prop_inspections.filter(status='completed').count(),
                'in_progress': prop_inspections.filter(status='in_progress').count(),
            })

        return Response({
            'stats': {
                'total_inspections': total_inspections,
                'completed': completed,
                'in_progress': in_progress,
                'pass_rate': pass_rate,
            },
            'recent_inspections': recent_data,
            'property_summary': property_summary,
        })