from django.db.models import Count, Q
from .models import Cart


def cart_item_count(request):
    """Make cart item count available to all templates"""
    cart_count = 0
    try:
        if request.user.is_authenticated:
            cart_count = Cart.objects.filter(
                user=request.user
            ).annotate(item_count=Count('items')).values_list('item_count', flat=True).first() or 0
    except Exception:
        pass
    return {'cart_item_count': cart_count}


def admin_unread_count(request):
    """Make admin unread inquiry count available to all templates"""
    unread = 0
    try:
        if request.user.is_authenticated and hasattr(request.user, 'is_admin') and request.user.is_admin:
            from adminpanel.models import Inquiry
            unread = Inquiry.objects.filter(is_read=False).count()
    except Exception:
        pass
    return {'unread_inquiries': unread}


def seller_unread_count(request):
    """Make seller unread message count available to all templates"""
    unread = 0
    try:
        if request.user.is_authenticated and hasattr(request.user, 'is_seller') and request.user.is_seller:
            from adminpanel.models import Inquiry
            seller = request.user.seller_profile
            unread = Inquiry.objects.filter(
                recipient_seller=seller, is_read=False
            ).count()
    except Exception:
        pass
    return {'seller_unread_messages': unread}


def buyer_unread_replies(request):
    """Make buyer unread reply count available to all templates"""
    count = 0
    try:
        if request.user.is_authenticated and hasattr(request.user, 'is_buyer') and request.user.is_buyer:
            from adminpanel.models import Inquiry
            count = Inquiry.objects.filter(
                sender=request.user,
                is_read=False,
            ).exclude(reply='').count()
    except Exception:
        pass
    return {'buyer_unread_replies': count}
