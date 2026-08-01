import random
from django.db import models
from django.utils import timezone
from users.models import User


class OTPVerification(models.Model):
    """OTP code sent via both SMS and email simultaneously."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otp_verifications')
    identifier_phone = models.CharField(max_length=20, blank=True, null=True)
    identifier_email = models.EmailField(blank=True, null=True)
    code = models.CharField(max_length=6)
    sms_sent = models.BooleanField(default=False)
    email_sent = models.BooleanField(default=False)
    verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'otp_verifications'
        verbose_name = 'OTP Verification'
        verbose_name_plural = 'OTP Verifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"OTP for {self.user.username} ({self.code})"

    @staticmethod
    def generate_code():
        return str(random.randint(100000, 999999))

    def is_valid(self):
        if self.verified:
            return False
        elapsed = (timezone.now() - self.created_at).total_seconds()
        return elapsed < 300  # 5 minutes

    @staticmethod
    def invalidate_old(user):
        OTPVerification.objects.filter(
            user=user, verified=False
        ).update(verified=True)
