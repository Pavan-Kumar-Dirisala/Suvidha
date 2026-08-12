from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.entry_view, name='entry'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path("register-complaint/", views.register_complaint, name="register_complaint"),
    path("ajax/subservices/", views.get_subservices, name="get_subservices"),
    path("logout/", views.logout_view, name="logout"),

    # ---- Admin ----
    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path(
        "admin-complaint/<int:complaint_id>/",
        views.admin_complaint_detail,
        name="admin_complaint_detail"
    ),
    path(
        "admin-complaint/<int:complaint_id>/update/",
        views.admin_update_complaint,
        name="admin_update_complaint"
    ),
    path("admin-logout/", views.admin_logout, name="admin_logout"),
    path("admin_analytics/", views.admin_analytics_dashboard, name="admin_analytics"),
    path(
    "complaint/<int:complaint_id>/",
    views.citizen_complaint_detail,
    name="citizen_complaint_detail"
),
path('demo-otp/', views.demo_otp, name='demo_otp'),
]

