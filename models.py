from django.db import models
import uuid

class VideoComplaint(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending Verification'),
        ('VERIFIED', 'Verified Original'),
        ('REJECTED', 'Rejected/Fake/Edited'),
    ]
    
    # db_index=True के साथ पूरी तरह सही फ़ील्ड
    complaint_id = models.CharField(db_index=True, max_length=12, unique=True, editable=False, default='')
    title = models.CharField(max_length=255)
    video_file = models.FileField(upload_to='complaints/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    # AI Analysis Fields
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    is_original = models.BooleanField(default=False)
    ai_transcript = models.TextField(blank=True, null=True)

    def save(self, *args, **kwargs):
        # अगर कंप्लेंट आईडी खाली है या सिर्फ खाली स्ट्रिंग है, तो नया जनरेट करें
        if not self.complaint_id or self.complaint_id == '':
            self.complaint_id = f"IN-{str(uuid.uuid4().int)[:8]}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.complaint_id} - {self.title}"