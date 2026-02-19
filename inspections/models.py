from django.db import models
from properties.models import Property, Area
from inspectors.models import Inspector
from templates_app.models import InspectionTemplate, ChecklistItem


class Inspection(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    RATING_CHOICES = [
        ('good', 'Good'),
        ('needs_attention', 'Needs Attention'),
        ('urgent', 'Urgent'),
    ]

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='inspections')
    area = models.ForeignKey(Area, on_delete=models.CASCADE, related_name='inspections')
    inspector = models.ForeignKey(Inspector, on_delete=models.CASCADE, related_name='inspections')
    template = models.ForeignKey(InspectionTemplate, on_delete=models.CASCADE, related_name='inspections')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    rating = models.CharField(max_length=20, choices=RATING_CHOICES, null=True, blank=True)
    notes = models.TextField(blank=True)
    signature = models.TextField(blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    parent_inspection = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='followups')

    def __str__(self):
        return f"{self.property.name} - {self.area.name} - {self.started_at.date()}"


class InspectionResponse(models.Model):
    STATUS_CHOICES = [
        ('yes', 'Yes'),
        ('no', 'No'),
        ('na', 'N/A'),
    ]

    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name='responses')
    checklist_item = models.ForeignKey(ChecklistItem, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, null=True, blank=True)
    is_critical = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    photo = models.ImageField(upload_to='inspection_photos/', null=True, blank=True)
    photo_timestamp = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['inspection', 'checklist_item']

    def __str__(self):
        return f"{self.inspection} - {self.checklist_item.label}"