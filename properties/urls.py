from django.urls import path
from .views import PropertyListCreateView, PropertyDetailView, AreaListCreateView, AreaDetailView

urlpatterns = [
    path('properties/', PropertyListCreateView.as_view()),
    path('properties/<int:pk>/', PropertyDetailView.as_view()),
    path('properties/<int:property_pk>/areas/', AreaListCreateView.as_view()),
    path('properties/<int:property_pk>/areas/<int:pk>/', AreaDetailView.as_view()),
]