from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Notification


@login_required
def notifications_view(request):
    """Notifications view"""
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    # Mark as read - single query instead of fetch + filter + update
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    context = {
        'notifications': notifications,
    }
    return render(request, 'users/notifications.html', context)


def create_notification(user, notification_type, title, message, link=None):
    """Helper function to create notifications"""
    Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        message=message,
        link=link
    )
