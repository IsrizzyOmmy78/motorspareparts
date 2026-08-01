import logging
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

from .models import OTPVerification
from .sms_utils import send_nextsms
from .sendafrica_utils import send_sendafrica_sms

logger = logging.getLogger(__name__)


@login_required
def request_otp(request):
    """Generate a 6-digit OTP and send it via both SMS and email simultaneously."""
    user = request.user

    if not user.phone_number or not user.email:
        messages.error(request, 'Both phone number and email must be set on your profile to receive OTP.')
        return redirect('profile')

    OTPVerification.invalidate_old(user)

    code = OTPVerification.generate_code()
    otp = OTPVerification.objects.create(
        user=user,
        identifier_phone=user.phone_number,
        identifier_email=user.email,
        code=code,
    )

    sms_message = f'Your verification code is: {code}\nIt expires in 5 minutes.\nDo not share this code.'
    email_subject = 'Your Verification Code - Motor Spare Parts'
    email_plain = (
        f'Hi {user.username},\n\n'
        f'Your verification code is: {code}\n\n'
        f'This code expires in 5 minutes.\n'
        f'If you did not request this, please ignore this email.\n\n'
        f'- Motor Spare Parts Team'
    )
    email_html = render_to_string('verification/otp_email.html', {'user': user, 'code': code})

    sms_ok_next = send_nextsms(user.phone_number, sms_message)
    sms_ok_sendafrica = send_sendafrica_sms(user.phone_number, sms_message)
    sms_ok = sms_ok_next or sms_ok_sendafrica

    try:
        send_mail(
            email_subject,
            email_plain,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            html_message=email_html,
            fail_silently=False,
        )
        otp.email_sent = True
    except Exception as e:
        logger.error('OTP email send failed for %s: %s', user.username, e)

    if sms_ok:
        otp.sms_sent = True
    else:
        logger.warning('OTP SMS send failed for %s via both NextSMS and SendAfrica', user.username)

    otp.save()

    if otp.sms_sent and otp.email_sent:
        messages.success(request, 'Verification code sent via SMS and email.')
    elif otp.sms_sent:
        messages.success(request, 'Verification code sent via SMS. Email delivery failed.')
    elif otp.email_sent:
        messages.success(request, 'Verification code sent via email. SMS delivery failed.')
    else:
        messages.error(request, 'Failed to send verification code. Please try again later.')
        return redirect('profile')

    return redirect('verify_otp')


@login_required
def verify_otp(request):
    """Verify the OTP code entered by the user."""
    user = request.user

    latest_otp = OTPVerification.objects.filter(
        user=user, verified=False
    ).order_by('-created_at').first()

    if not latest_otp or not latest_otp.is_valid():
        messages.error(request, 'No valid verification code found. Please request a new one.')
        return redirect('request_otp')

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()

        if code == latest_otp.code:
            latest_otp.verified = True
            latest_otp.save()

            user.is_verified = True
            user.save()

            messages.success(request, 'Your account has been verified successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Invalid verification code. Please try again.')

    context = {
        'otp': latest_otp,
    }
    return render(request, 'verification/verify_otp.html', context)
