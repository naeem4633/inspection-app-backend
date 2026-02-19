from django.urls import path
from .views import (
    InspectionListCreateView,
    InspectionDetailView,
    InspectionResponseUpdateView,
    InspectionReportView,
)

urlpatterns = [
    path('inspections/', InspectionListCreateView.as_view()),
    path('inspections/<int:pk>/', InspectionDetailView.as_view()),
    path('inspections/<int:inspection_pk>/responses/<int:item_pk>/', InspectionResponseUpdateView.as_view()),
    path('inspections/<int:pk>/report/', InspectionReportView.as_view()),
]