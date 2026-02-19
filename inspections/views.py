from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Count, Avg, F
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
        critical_issues = []

        for r in responses:
            cat = r.checklist_item.category
            if cat not in by_category:
                by_category[cat] = []
            total += 1
            if r.status == 'yes':
                passed += 1
            elif r.status == 'no':
                failed += 1

            item_data = {
                'id': r.id,
                'label': r.checklist_item.label,
                'status': r.status,
                'is_critical': r.is_critical,
                'notes': r.notes,
                'photo': request.build_absolute_uri(r.photo.url) if r.photo else None,
                'photo_timestamp': r.photo_timestamp,
            }
            by_category[cat].append(item_data)

            if r.is_critical and r.status == 'no':
                critical_issues.append({**item_data, 'category': cat})

        followups = Inspection.objects.filter(parent_inspection=inspection).values('id', 'started_at', 'status', 'rating')

        return Response({
            'inspection': {
                'id': inspection.id,
                'property': inspection.property.name,
                'address': inspection.property.address,
                'area': inspection.area.name,
                'inspector': inspection.inspector.name,
                'template': inspection.template.name,
                'status': inspection.status,
                'rating': inspection.rating,
                'started_at': inspection.started_at,
                'completed_at': inspection.completed_at,
                'notes': inspection.notes,
                'signature': inspection.signature,
                'parent_inspection': inspection.parent_inspection_id,
            },
            'summary': {
                'total': total,
                'passed': passed,
                'failed': failed,
                'na': total - passed - failed,
                'pass_rate': round((passed / total * 100), 1) if total > 0 else 0,
                'critical_count': len(critical_issues),
            },
            'critical_issues': critical_issues,
            'by_category': by_category,
            'followups': list(followups),
        })


class IssuesTrackerView(APIView):
    def get(self, request):
        property_id = request.query_params.get('property')

        responses = InspectionResponse.objects.filter(
            status='no'
        ).select_related(
            'checklist_item', 'inspection__property', 'inspection__area', 'inspection__inspector'
        ).order_by('-inspection__started_at')

        if property_id:
            responses = responses.filter(inspection__property_id=property_id)

        issues_map = {}
        for r in responses:
            key = f"{r.inspection.property_id}_{r.checklist_item_id}"
            if key not in issues_map:
                issues_map[key] = {
                    'checklist_item_id': r.checklist_item_id,
                    'label': r.checklist_item.label,
                    'category': r.checklist_item.category,
                    'property_id': r.inspection.property_id,
                    'property_name': r.inspection.property.name,
                    'occurrences': [],
                    'is_critical': False,
                }
            issues_map[key]['occurrences'].append({
                'inspection_id': r.inspection_id,
                'area': r.inspection.area.name,
                'inspector': r.inspection.inspector.name,
                'date': r.inspection.started_at,
                'notes': r.notes,
                'is_critical': r.is_critical,
            })
            if r.is_critical:
                issues_map[key]['is_critical'] = True

        issues = sorted(issues_map.values(), key=lambda x: len(x['occurrences']), reverse=True)
        for issue in issues:
            issue['occurrence_count'] = len(issue['occurrences'])

        return Response({'issues': issues})


class InspectorStatsView(APIView):
    def get(self, request):
        from inspectors.models import Inspector
        from django.db.models import Count, Q

        inspectors = Inspector.objects.all()
        stats = []

        for inspector in inspectors:
            inspections = Inspection.objects.filter(inspector=inspector, status='completed')
            total = inspections.count()
            if total == 0:
                continue

            total_responses = InspectionResponse.objects.filter(
                inspection__inspector=inspector,
                inspection__status='completed'
            ).exclude(status=None)

            passed = total_responses.filter(status='yes').count()
            total_r = total_responses.count()
            pass_rate = round((passed / total_r * 100), 1) if total_r > 0 else 0

            completed_with_time = inspections.exclude(completed_at=None)
            avg_minutes = 0
            if completed_with_time.exists():
                times = [(i.completed_at - i.started_at).total_seconds() / 60 for i in completed_with_time]
                avg_minutes = round(sum(times) / len(times), 1)

            stats.append({
                'id': inspector.id,
                'name': inspector.name,
                'total_inspections': total,
                'pass_rate': pass_rate,
                'avg_duration_minutes': avg_minutes,
                'critical_flags': InspectionResponse.objects.filter(
                    inspection__inspector=inspector,
                    is_critical=True
                ).count(),
            })

        return Response({'inspector_stats': stats})


class AdminDashboardView(APIView):
    def get(self, request):
        from properties.models import Property
        from inspectors.models import Inspector
        from django.db.models import Count, Q
        from collections import defaultdict
        import datetime

        total_inspections = Inspection.objects.count()
        completed = Inspection.objects.filter(status='completed').count()
        in_progress = Inspection.objects.filter(status='in_progress').count()
        critical_open = InspectionResponse.objects.filter(is_critical=True, status='no').count()

        total_responses = InspectionResponse.objects.filter(
            inspection__status='completed'
        ).exclude(status=None).count()
        passed_responses = InspectionResponse.objects.filter(
            inspection__status='completed', status='yes'
        ).count()
        overall_pass_rate = round((passed_responses / total_responses * 100), 1) if total_responses > 0 else 0

        rating_dist = {
            'good': Inspection.objects.filter(rating='good').count(),
            'needs_attention': Inspection.objects.filter(rating='needs_attention').count(),
            'urgent': Inspection.objects.filter(rating='urgent').count(),
        }

        last_30 = []
        today = timezone.now().date()
        for i in range(29, -1, -1):
            day = today - datetime.timedelta(days=i)
            count = Inspection.objects.filter(started_at__date=day).count()
            last_30.append({'date': str(day), 'count': count})

        property_stats = []
        for prop in Property.objects.all():
            prop_i = Inspection.objects.filter(property=prop, status='completed')
            total_r = InspectionResponse.objects.filter(inspection__property=prop, inspection__status='completed').exclude(status=None).count()
            passed_r = InspectionResponse.objects.filter(inspection__property=prop, inspection__status='completed', status='yes').count()
            property_stats.append({
                'id': prop.id,
                'name': prop.name,
                'total_inspections': Inspection.objects.filter(property=prop).count(),
                'pass_rate': round((passed_r / total_r * 100), 1) if total_r > 0 else 0,
                'critical_open': InspectionResponse.objects.filter(
                    inspection__property=prop, is_critical=True, status='no'
                ).count(),
                'last_inspection': Inspection.objects.filter(property=prop).order_by('-started_at').values_list('started_at', flat=True).first(),
            })

        category_breakdown = {}
        for r in InspectionResponse.objects.select_related('checklist_item').exclude(status=None):
            cat = r.checklist_item.category
            if cat not in category_breakdown:
                category_breakdown[cat] = {'passed': 0, 'failed': 0, 'na': 0}
            if r.status == 'yes':
                category_breakdown[cat]['passed'] += 1
            elif r.status == 'no':
                category_breakdown[cat]['failed'] += 1
            else:
                category_breakdown[cat]['na'] += 1

        category_list = [
            {'category': k, **v, 'pass_rate': round(v['passed'] / (v['passed'] + v['failed']) * 100, 1) if (v['passed'] + v['failed']) > 0 else 0}
            for k, v in category_breakdown.items()
        ]

        return Response({
            'overview': {
                'total_inspections': total_inspections,
                'completed': completed,
                'in_progress': in_progress,
                'critical_open': critical_open,
                'overall_pass_rate': overall_pass_rate,
            },
            'rating_distribution': rating_dist,
            'inspections_over_time': last_30,
            'property_stats': property_stats,
            'category_breakdown': category_list,
        })


class ComparisonView(APIView):
    def get(self, request):
        id1 = request.query_params.get('id1')
        id2 = request.query_params.get('id2')

        if not id1 or not id2:
            return Response({'error': 'id1 and id2 required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            i1 = Inspection.objects.select_related('property', 'area', 'inspector').prefetch_related('responses__checklist_item').get(pk=id1)
            i2 = Inspection.objects.select_related('property', 'area', 'inspector').prefetch_related('responses__checklist_item').get(pk=id2)
        except Inspection.DoesNotExist:
            return Response({'error': 'One or both inspections not found'}, status=status.HTTP_404_NOT_FOUND)

        r1_map = {r.checklist_item_id: r for r in i1.responses.all()}
        r2_map = {r.checklist_item_id: r for r in i2.responses.all()}

        all_items = set(r1_map.keys()) | set(r2_map.keys())
        comparison = []

        for item_id in all_items:
            r1 = r1_map.get(item_id)
            r2 = r2_map.get(item_id)
            item = (r1 or r2).checklist_item
            s1 = r1.status if r1 else None
            s2 = r2.status if r2 else None
            changed = s1 != s2
            comparison.append({
                'item_id': item_id,
                'label': item.label,
                'category': item.category,
                'inspection1_status': s1,
                'inspection2_status': s2,
                'changed': changed,
                'improved': s1 == 'no' and s2 == 'yes',
                'degraded': s1 == 'yes' and s2 == 'no',
            })

        comparison.sort(key=lambda x: (not x['changed'], x['category']))

        return Response({
            'inspection1': {
                'id': i1.id, 'property': i1.property.name, 'area': i1.area.name,
                'inspector': i1.inspector.name, 'date': i1.started_at, 'rating': i1.rating,
            },
            'inspection2': {
                'id': i2.id, 'property': i2.property.name, 'area': i2.area.name,
                'inspector': i2.inspector.name, 'date': i2.started_at, 'rating': i2.rating,
            },
            'comparison': comparison,
            'summary': {
                'total_items': len(comparison),
                'changed': sum(1 for c in comparison if c['changed']),
                'improved': sum(1 for c in comparison if c['improved']),
                'degraded': sum(1 for c in comparison if c['degraded']),
            }
        })