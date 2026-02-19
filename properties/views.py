from rest_framework import generics
from .models import Property, Area
from .serializers import PropertySerializer, AreaSerializer


class PropertyListCreateView(generics.ListCreateAPIView):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer


class PropertyDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Property.objects.all()
    serializer_class = PropertySerializer


class AreaListCreateView(generics.ListCreateAPIView):
    serializer_class = AreaSerializer

    def get_queryset(self):
        return Area.objects.filter(property_id=self.kwargs['property_pk'])

    def perform_create(self, serializer):
        serializer.save(property_id=self.kwargs['property_pk'])


class AreaDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AreaSerializer

    def get_queryset(self):
        return Area.objects.filter(property_id=self.kwargs['property_pk'])