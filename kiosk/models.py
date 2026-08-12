from django.db import models
import os
from uuid import uuid4

def complaint_document_path(instance, filename):
    ext = filename.split('.')[-1]
    return f"complaints/temp.{ext}"



# -------------------
# Citizen Registry (Gov Master Data)
# -------------------
class CitizenRegistry(models.Model):
    uid = models.CharField(max_length=12, unique=True)  # MOCK Aadhaar
    name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=10, unique=True)
    address = models.TextField()
    dob = models.DateField()

    def __str__(self):
        return f"{self.name} ({self.uid})"


# -------------------
# Citizen (Active User / Session)
# -------------------
class Citizen(models.Model):
    registry = models.ForeignKey(
        CitizenRegistry, on_delete=models.CASCADE, related_name="citizens"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.registry.name


# -------------------
# Services (Electricity, Water, etc.)
# -------------------
class Service(models.Model):
    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# -------------------
# Sub-Services (Waste, Drainage, etc.)
# -------------------
class SubService(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.service.name} - {self.name}"


# -------------------
# Citizen ↔ Service Mapping (Service Numbers)
# -------------------
class CitizenService(models.Model):
    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    sub_service = models.ForeignKey(
        SubService, null=True, blank=True, on_delete=models.SET_NULL
    )
    service_number = models.CharField(max_length=50)

    class Meta:
        unique_together = ("citizen", "service", "service_number")

    def __str__(self):
        return f"{self.citizen.registry.name} - {self.service.name}"


# -------------------
# Complaints (Unified)
# -------------------
class Complaint(models.Model):
    STATUS_CHOICES = [
        ("Submitted", "Submitted"),
        ("In Review", "In Review"),
        ("Resolved", "Resolved"),
        ("Rejected", "Rejected"),
    ]

    citizen = models.ForeignKey(Citizen, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    sub_service = models.ForeignKey(SubService, null=True, blank=True, on_delete=models.SET_NULL)
    service_number = models.CharField(max_length=50)

    description = models.TextField()
    document = models.FileField(
        upload_to=complaint_document_path,
        blank=True,
        null=True
    )
    remarks = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="Submitted")
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new and self.document:
            ext = self.document.name.split('.')[-1]
            new_name = f"complaints/complaint_{self.id}.{ext}"

            if self.document.name != new_name:
                self.document.name = new_name
                super().save(update_fields=["document"])
    def __str__(self):
        return f"{self.service.name} Complaint #{self.id}"

# kiosk/models.py
class Employee(models.Model):
    employee_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    password = models.CharField(max_length=128)  # demo ok
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee_id} - {self.service.name}"


from django.utils.timezone import now

class ComplaintHistory(models.Model):
    ACTION_CHOICES = [
        ("Submitted", "Submitted"),
        ("In Review", "In Review"),
        ("Resolved", "Resolved"),
        ("Rejected", "Rejected"),
    ]

    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name="history"
    )

    updated_by = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(max_length=30, choices=ACTION_CHOICES)
    remarks = models.TextField(blank=True)
    updated_at = models.DateTimeField(default=now)

    def __str__(self):
        return f"Complaint #{self.complaint.id} - {self.action}"
