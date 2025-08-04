# transport/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
import qrcode
from io import BytesIO
from django.core.files import File
from django.utils.timezone import now
import uuid

User = settings.AUTH_USER_MODEL

class TransportPass(models.Model):
    PASS_TYPES = (
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pass_type = models.CharField(max_length=20, choices=PASS_TYPES)
    is_paid = models.BooleanField(default=False)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_to = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    pass_id = models.CharField(max_length=12, unique=True, editable=False, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.pass_id:
            # Generate a unique alphanumeric ID (e.g. P4SS1D89WXYZ)
            self.pass_id = uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)

    def generate_qr_code(self):
        timestamp = self.created_at.timestamp() if self.created_at else now().timestamp()
        data = f"{self.user.username}-{self.pass_type}-{timestamp}"
        img = qrcode.make(data)
        blob = BytesIO()
        img.save(blob, 'PNG')
        self.qr_code.save(f"{self.user.username}_qr.png", File(blob), save=False)

    def __str__(self):
        return f"{self.user.username} - {self.pass_type} pass"

class AgberoReport(models.Model):
    reporter = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField()
    location = models.CharField(max_length=255)  # e.g., "Oshodi, Lagos"
    latitude = models.FloatField()
    longitude = models.FloatField()
    verified = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report by {self.reporter.username} at {self.location}"

class Route(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    stops = models.TextField(help_text="Comma-separated list")
    
    @property
    def stops_list(self):
        return [s.strip() for s in self.stops.split(',') if s.strip()]

class Bus(models.Model):
    route = models.ForeignKey(Route, on_delete=models.SET_NULL, null=True)
    driver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'role': 'driver'})
    plate_number = models.CharField(max_length=20, unique=True)
    capacity = models.PositiveIntegerField(default=14)

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('report', 'Agbero Report'),
        ('route_assignment', 'Route Assignment'),
        ('general', 'General'),
    ]

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    message = models.TextField()
    report = models.ForeignKey(
        'AgberoReport',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES, default='general')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"To: {self.recipient.username} | Type: {self.type} | Read: {self.is_read}"
    

class TravelUpdate(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='travel_updates/', blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title