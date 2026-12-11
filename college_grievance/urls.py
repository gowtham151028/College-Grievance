from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from grievances import views

urlpatterns = [
    path('admin/update/<int:grievance_id>/', views.admin_update_grievance, name='update_grievance'),
    path('admin/', admin.site.urls),
    path('', include('grievances.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
