from django.contrib import admin
from .models import VideoComplaint

@admin.register(VideoComplaint)
class VideoComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'status', 'uploaded_at', 'is_original')
    list_filter = ('status', 'is_original')