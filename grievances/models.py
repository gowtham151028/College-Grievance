from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = (
        ('STUDENT', 'Student'),
        ('ADMIN', 'Admin'),
        ('STAFF', 'Department Staff'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STUDENT')
    department_name = models.CharField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.CharField(max_length=50, default='fa-folder')
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name

class Grievance(models.Model):
    STATUS_CHOICES = (
        ('SUBMITTED', 'Submitted'),
        ('UNDER_REVIEW', 'Under Review'),
        ('IN_PROGRESS', 'In Progress'),
        ('RESOLVED', 'Resolved'),
        ('REJECTED', 'Rejected'),
    )
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('EMERGENCY', 'Emergency'),
    )

    complaint_id = models.CharField(max_length=20, unique=True, blank=True)
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_grievances')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=150, default='Campus Main Block', help_text="e.g. Block A - Room 204, Canteen, etc.")
    student_image = models.ImageField(upload_to='complaints/', blank=True, null=True, help_text="Supporting photo/evidence")

    # Status & Priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SUBMITTED')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    ai_predicted_priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    ai_confidence = models.FloatField(default=0.85)
    ai_reasoning = models.TextField(blank=True, null=True)

    # Admin Management & Resolution
    admin_response = models.TextField(blank=True, null=True, help_text="Notes/response from admin")
    action_taken = models.TextField(blank=True, null=True, help_text="Details of action taken to solve problem")
    assigned_department = models.CharField(max_length=100, blank=True, null=True)
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_grievances',
    )
    resolution_proof = models.ImageField(upload_to='resolutions/', blank=True, null=True, help_text="Proof image of resolution")
    resolution_date = models.DateTimeField(blank=True, null=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_grievances')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        is_new = not self.pk
        super().save(*args, **kwargs)
        if not self.complaint_id:
            self.complaint_id = f"GRV-{1000 + self.id}"
            super().save(update_fields=['complaint_id'])

    def __str__(self):
        return f"{self.complaint_id or 'New'} - {self.title} [{self.get_status_display()}]"

class ActionLog(models.Model):
    grievance = models.ForeignKey(Grievance, on_delete=models.CASCADE, related_name='action_logs')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action_type = models.CharField(max_length=50)
    old_status = models.CharField(max_length=20, blank=True, null=True)
    new_status = models.CharField(max_length=20, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.created_at.strftime('%Y-%m-%d %H:%M')}] {self.action_type} on {self.grievance.complaint_id}"

class Notification(models.Model):
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    grievance = models.ForeignKey(Grievance, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.recipient.username}: {self.title}"
