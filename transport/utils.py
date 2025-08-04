from .models import Notification, User

def notify_user(recipient, message, type='general', report=None):
    Notification.objects.create(
        recipient=recipient,
        message=message,
        type=type,
        report=report
    )

def notify_group(role, message, type='general', report=None):
    users = User.objects.filter(role=role)
    for user in users:
        notify_user(user, message, type, report)
