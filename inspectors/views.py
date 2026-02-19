from rest_framework import generics
from .models import Inspector
from .serializers import InspectorSerializer


class InspectorListCreateView(generics.ListCreateAPIView):
    queryset = Inspector.objects.all()
    serializer_class = InspectorSerializer