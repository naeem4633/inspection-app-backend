from django.db import models

class Property(models.Model):
    name = models.CharField(max_length=255)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'properties'

    def __str__(self):
        return self.name


class Area(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='areas')
    name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.property.name} - {self.name}"