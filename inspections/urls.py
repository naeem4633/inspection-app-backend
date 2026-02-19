from django.urls import path
from .views import (
    InspectionListCreateView,
    InspectionDetailView,
    InspectionResponseUpdateView,
    InspectionReportView,
    IssuesTrackerView,
    InspectorStatsView,
    AdminDashboardView,
    ComparisonView,
)

urlpatterns = [
    path('inspections/', InspectionListCreateView.as_view()),
    path('inspections/<int:pk>/', InspectionDetailView.as_view()),
    path('inspections/<int:inspection_pk>/responses/<int:item_pk>/', InspectionResponseUpdateView.as_view()),
    path('inspections/<int:pk>/report/', InspectionReportView.as_view()),
    path('issues/', IssuesTrackerView.as_view()),
    path('inspector-stats/', InspectorStatsView.as_view()),
    path('admin-dashboard/', AdminDashboardView.as_view()),
    path('comparison/', ComparisonView.as_view()),
]