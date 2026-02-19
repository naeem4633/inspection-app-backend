from django.urls import path
from .views import TemplateListView, TemplateDetailView, ChecklistItemListView

urlpatterns = [
    path('templates/', TemplateListView.as_view()),
    path('templates/<int:pk>/', TemplateDetailView.as_view()),
    path('templates/<int:template_pk>/items/', ChecklistItemListView.as_view()),
]