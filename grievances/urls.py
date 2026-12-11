from django.urls import path
from . import views

urlpatterns = [
    # Auth & Home
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    # Student Portal
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('submit/', views.submit_grievance, name='submit_grievance'),
    path('grievance/<int:grievance_id>/', views.grievance_detail, name='grievance_detail'),

    # Admin Portal
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # AI & Notification APIs
    path('api/predict-priority/', views.api_predict_priority, name='api_predict_priority'),
    path('api/notifications/', views.api_notifications, name='api_notifications'),
    path('api/notifications/mark-read/', views.api_mark_notifications_read, name='api_mark_notifications_read'),
]
