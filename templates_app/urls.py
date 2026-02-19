from django.urls import path
from .views import (
    TemplateListView, TemplateDetailView, TemplateCreateView, TemplateDeleteView,
    ChecklistItemListView, ChecklistItemCreateView, ChecklistItemDeleteView
)

urlpatterns = [
    path('templates/', TemplateListView.as_view()),
    path('templates/<int:pk>/', TemplateDetailView.as_view()),
    path('templates/create/', TemplateCreateView.as_view()),
    path('templates/<int:pk>/delete/', TemplateDeleteView.as_view()),
    path('templates/<int:template_pk>/items/', ChecklistItemListView.as_view()),
    path('templates/items/create/', ChecklistItemCreateView.as_view()),
    path('templates/items/<int:pk>/', ChecklistItemDeleteView.as_view()),
]