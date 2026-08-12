from django.contrib import admin
from django.utils.html import format_html
from .models import (
    CitizenRegistry,
    Citizen,
    Service,
    SubService,
    CitizenService,
    Complaint,
    Employee,
    ComplaintHistory
)

# ==========================
# Citizen Registry (Gov DB)
# ==========================
@admin.register(CitizenRegistry)
class CitizenRegistryAdmin(admin.ModelAdmin):
    list_display = ("uid", "name", "mobile", "dob")
    search_fields = ("uid", "name", "mobile")
    ordering = ("name",)


# ==========================
# Citizen (Active Users)
# ==========================
@admin.register(Citizen)
class CitizenAdmin(admin.ModelAdmin):
    list_display = ("id", "registry_name", "registry_mobile", "created_at")
    search_fields = ("registry__name", "registry__mobile")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)

    def registry_name(self, obj):
        return obj.registry.name

    def registry_mobile(self, obj):
        return obj.registry.mobile

    registry_name.short_description = "Name"
    registry_mobile.short_description = "Mobile"


# ==========================
# Services
# ==========================
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("code", "name")
    search_fields = ("code", "name")
    ordering = ("name",)


# ==========================
# Sub Services
# ==========================
@admin.register(SubService)
class SubServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "service")
    list_filter = ("service",)
    search_fields = ("name",)
    ordering = ("service", "name")


# ==========================
# Citizen ↔ Service Mapping
# ==========================
@admin.register(CitizenService)
class CitizenServiceAdmin(admin.ModelAdmin):
    list_display = (
        "citizen_name",
        "service",
        "sub_service",
        "service_number",
    )
    list_filter = ("service", "sub_service")
    search_fields = (
        "service_number",
        "citizen__registry__name",
        "citizen__registry__mobile",
    )

    def citizen_name(self, obj):
        return obj.citizen.registry.name

    citizen_name.short_description = "Citizen"


# ==========================
# Complaints (FINAL – SINGLE REGISTRATION)
# ==========================



@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "citizen_name",
        "service",
        "sub_service",
        "short_description",
        "status",
        "document_link",
        "created_at",
    )

    list_filter = ("service", "sub_service", "status")

    search_fields = (
        "service_number",
        "citizen__registry__name",
        "citizen__registry__mobile",
        "description",
    )

    ordering = ("-created_at",)

    readonly_fields = ("created_at", "document_link")

    fieldsets = (
        ("Citizen Details", {
            "fields": ("citizen", "service", "sub_service", "service_number")
        }),
        ("Complaint Details", {
            "fields": ("description", "document", "document_link")
        }),
        ("Status", {
            "fields": ("status", "created_at")
        }),
    )

    actions = ["mark_in_review", "mark_resolved", "mark_rejected"]

    # ------------------
    # Helper Fields
    # ------------------
    def citizen_name(self, obj):
        return obj.citizen.registry.name
    citizen_name.short_description = "Citizen"

    def short_description(self, obj):
        return obj.description[:50] + "..." if len(obj.description) > 50 else obj.description
    short_description.short_description = "Description"

    def document_link(self, obj):
        if obj.document:
            return format_html(
                '<a href="{}" target="_blank">View Document</a>',
                obj.document.url
            )
        return "No Document"
    document_link.short_description = "Uploaded Proof"

    # ------------------
    # Admin Actions
    # ------------------
    def mark_in_review(self, request, queryset):
        queryset.update(status="In Review")

    def mark_resolved(self, request, queryset):
        queryset.update(status="Resolved")

    def mark_rejected(self, request, queryset):
        queryset.update(status="Rejected")
@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id",
        "name",
        "service",
        "is_active",
        "created_at",
    )
    list_filter = ("service", "is_active")
    search_fields = ("employee_id", "name")
    ordering = ("service", "employee_id")
    readonly_fields = ("created_at",)

    fieldsets = (
        ("Employee Credentials", {
            "fields": ("employee_id", "password")
        }),
        ("Employee Details", {
            "fields": ("name", "service", "is_active")
        }),
        ("System Info", {
            "fields": ("created_at",)
        }),
    )

    @admin.register(ComplaintHistory)
    class ComplaintHistoryAdmin(admin.ModelAdmin):
        list_display = (
            "complaint",
            "action",
            "updated_by",
            "updated_at",
        )
        list_filter = ("action", "updated_at")
        search_fields = (
            "complaint__id",
            "updated_by__employee_id",
        )
