from django.urls import path
from .views import InspectorListCreateView

urlpatterns = [
    path('inspectors/', InspectorListCreateView.as_view()),
]