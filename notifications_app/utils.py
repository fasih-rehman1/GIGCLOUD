from notifications_app.models import Notification


def create_notification(user, title, body, kind=Notification.TYPE_INFO):
    Notification.objects.create(user=user, title=title, body=body, kind=kind)
