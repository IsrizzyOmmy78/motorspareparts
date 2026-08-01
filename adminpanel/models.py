from django.db import models
from users.models import User


class Inquiry(models.Model):
    """Contact inquiry / message model - supports buyer-to-admin and buyer-to-seller messaging"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]

    RECIPIENT_CHOICES = [
        ('admin', 'Admin'),
        ('seller', 'Seller'),
    ]
    
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_inquiries', null=True, blank=True)
    recipient_type = models.CharField(max_length=10, choices=RECIPIENT_CHOICES, default='admin')
    recipient_seller = models.ForeignKey('sellers.Seller', on_delete=models.CASCADE, related_name='received_inquiries', null=True, blank=True)
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    reply = models.TextField(blank=True, null=True)
    replied_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'inquiries'
        verbose_name = 'Inquiry'
        verbose_name_plural = 'Inquiries'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.subject}"

    @property
    def latest_reply(self):
        return self.replies.order_by('-created_at').first()


class MessageReply(models.Model):
    """Individual reply in a conversation thread"""
    inquiry = models.ForeignKey(Inquiry, on_delete=models.CASCADE, related_name='replies')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='message_replies')
    sender_type = models.CharField(max_length=10, choices=[('buyer', 'Buyer'), ('seller', 'Seller'), ('admin', 'Admin')])
    reply = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'message_replies'
        verbose_name = 'Message Reply'
        verbose_name_plural = 'Message Replies'
        ordering = ['created_at']

    def __str__(self):
        return f"Reply by {self.sender.username} on {self.inquiry.subject}"
