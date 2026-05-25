from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from complaints import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.upload_video, name='upload_video'), # मुख्य पेज पर फॉर्म खुलेगा
    path('track/', views.track_complaint, name='track_complaint'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    