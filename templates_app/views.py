from rest_framework import generics
from .models import InspectionTemplate, ChecklistItem
from .serializers import InspectionTemplateSerializer, ChecklistItemSerializer


class TemplateListView(generics.ListAPIView):
    queryset = InspectionTemplate.objects.filter(is_active=True)
    serializer_class = InspectionTemplateSerializer


class TemplateDetailView(generics.RetrieveAPIView):
    queryset = InspectionTemplate.objects.all()
    serializer_class = InspectionTemplateSerializer


class ChecklistItemListView(generics.ListAPIView):
    serializer_class = ChecklistItemSerializer

    def get_queryset(self):
        return ChecklistItem.objects.filter(template_id=self.kwargs['template_pk'])