from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import InspectionTemplate, ChecklistItem
from .serializers import InspectionTemplateSerializer, ChecklistItemSerializer


class TemplateListView(generics.ListAPIView):
    queryset = InspectionTemplate.objects.filter(is_active=True)
    serializer_class = InspectionTemplateSerializer


class TemplateDetailView(generics.RetrieveAPIView):
    queryset = InspectionTemplate.objects.all()
    serializer_class = InspectionTemplateSerializer


class TemplateCreateView(generics.CreateAPIView):
    queryset = InspectionTemplate.objects.all()
    serializer_class = InspectionTemplateSerializer


class TemplateDeleteView(generics.DestroyAPIView):
    queryset = InspectionTemplate.objects.all()
    serializer_class = InspectionTemplateSerializer


class ChecklistItemListView(generics.ListAPIView):
    serializer_class = ChecklistItemSerializer

    def get_queryset(self):
        return ChecklistItem.objects.filter(template_id=self.kwargs['template_pk'])


class ChecklistItemCreateView(generics.CreateAPIView):
    queryset = ChecklistItem.objects.all()
    serializer_class = ChecklistItemSerializer


class ChecklistItemDeleteView(generics.DestroyAPIView):
    queryset = ChecklistItem.objects.all()
    serializer_class = ChecklistItemSerializer