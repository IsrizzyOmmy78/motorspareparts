from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm, SetNewPasswordForm
from .models import User, PasswordResetToken
from verification.sendafrica_utils import send_sendafrica_sms


def authenticate_with_username_or_email(request, username_or_email, password):
    """Authenticate with either username or email while keeping email lookup unambiguous."""
    identifier = username_or_email.strip()
    user = authenticate(request, username=identifier, password=password)

    if user is not None:
        return user, None

    matching_users = User.objects.filter(email__iexact=identifier)
    if matching_users.count() > 1:
        return None, 'More than one account uses this email. Please log in with your username.'

    user_obj = matching_users.first()
    if user_obj is None:
        return None, None

    user = authenticate(request, username=user_obj.username, password=password)
    return user, None


def register_view(request):
    """User registration view - sends OTP to phone before activating account"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # If registering as seller, create a basic seller profile
            if user.role == 'seller':
                from sellers.models import Seller
                try:
                    seller = user.seller_profile
                except Seller.DoesNotExist:
                    Seller.objects.create(
                        user=user,
                        business_name=user.username,
                        shop_address='To be updated',
                        shop_city='To be updated',
                        shop_country='To be updated',
                        is_active=True,
                        is_verified=False
                    )

            from verification.models import OTPVerification
            from verification.sendafrica_utils import send_sendafrica_sms

            OTPVerification.invalidate_old(user)

            code = OTPVerification.generate_code()
            OTPVerification.objects.create(
                user=user,
                identifier_phone=user.phone_number,
                identifier_email=user.email,
                code=code,
            )

            sms_message = f'Your Motor Spare Parts verification code is: {code}\nIt expires in 5 minutes.'
            send_sendafrica_sms(user.phone_number, sms_message)

            request.session['reg_user_id'] = user.id
            messages.success(request, 'A verification code has been sent to your phone.')
            return redirect('verify_registration')
    else:
        form = UserRegistrationForm()
    return render(request, 'users/register.html', {'form': form})


def verify_registration_view(request):
    """Verify phone OTP after registration, then log the user in."""
    from verification.models import OTPVerification

    reg_user_id = request.session.get('reg_user_id')
    if not reg_user_id:
        messages.error(request, 'Please register first.')
        return redirect('register')

    try:
        user = User.objects.get(pk=reg_user_id)
    except User.DoesNotExist:
        messages.error(request, 'Registration session expired. Please register again.')
        return redirect('register')

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()

        otp = OTPVerification.objects.filter(
            user=user, code=code, verified=False
        ).order_by('-created_at').first()

        if otp and otp.is_valid():
            otp.verified = True
            otp.save()

            user.is_verified = True
            user.save()

            from django.contrib.auth import login
            login(request, user)

            request.session.pop('reg_user_id', None)

            messages.success(request, 'Account verified successfully! Welcome!')
            if user.role == 'seller':
                return redirect('seller_register')
            return redirect('home')
        else:
            messages.error(request, 'Invalid or expired verification code.')

    latest_otp = OTPVerification.objects.filter(
        user=user, verified=False
    ).order_by('-created_at').first()
    phone_display = user.phone_number[-4:] if user.phone_number else ''

    return render(request, 'users/verify_registration.html', {
        'phone_last4': phone_display,
        'otp_expired': latest_otp is None or not latest_otp.is_valid(),
    })


def login_view(request):
    """User login view - role-based authentication and redirects"""
    # Redirect if already logged in
    if request.user.is_authenticated:
        if request.user.role == 'buyer':
            return redirect('home')
        elif request.user.role == 'seller':
            return redirect('seller_dashboard')
        elif request.user.role == 'admin':
            return redirect('admin_dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
            return render(request, 'users/login.html')
        
        user, auth_error = authenticate_with_username_or_email(request, username, password)
        if auth_error:
            messages.error(request, auth_error)
            return render(request, 'users/login.html')
        
        if user is not None:
            # Check if user role exists
            if not user.role:
                messages.error(request, 'User account is not properly configured.')
                return render(request, 'users/login.html')
            
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            
            # Redirect based on user role
            if user.role == 'buyer':
                messages.success(request, f'Welcome back, {user.username}!')
                return redirect('home')
            elif user.role == 'seller':
                # Check if seller profile exists and is active
                from sellers.models import Seller
                try:
                    seller = user.seller_profile
                    
                    # Check if seller is active
                    if not seller.is_active:
                        messages.error(request, 'Your seller account has been deactivated. Please contact support.')
                        logout(request)
                        return redirect('login')
                    
                    # Check if seller is verified (optional - can still access dashboard)
                    if not seller.is_verified:
                        messages.warning(request, 'Your seller account is pending verification. You can still manage your products.')
                    
                    messages.success(request, f'Welcome back, {user.first_name or user.username}! You are now in seller mode.')
                    return redirect('seller_dashboard')
                    
                except Seller.DoesNotExist:
                    # No seller profile found - redirect to complete registration
                    messages.info(request, 'Please complete your seller profile to access the dashboard.')
                    return redirect('seller_register')
            elif user.role == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'users/login.html')


def admin_login_view(request):
    """Admin login view - only allows admin users"""
    # Redirect if already logged in
    if request.user.is_authenticated:
        if request.user.is_admin:
            return redirect('admin_dashboard')
        else:
            return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if not username or not password:
            messages.error(request, 'Please enter both username and password.')
            return render(request, 'users/admin_login.html')
        
        user, auth_error = authenticate_with_username_or_email(request, username, password)
        if auth_error:
            messages.error(request, auth_error)
            return render(request, 'users/admin_login.html')
        
        if user is not None:
            # Check if user is admin
            if user.role == 'admin':
                login(request, user)
                messages.success(request, f'Welcome back, Administrator {user.username}!')
                return redirect('admin_dashboard')
            else:
                messages.error(request, 'Access denied. Admin account required.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'users/admin_login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


@login_required
def profile_view(request):
    """User profile view"""
    user = request.user
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=user)
    return render(request, 'users/profile.html', {'form': form, 'user': user})


def forgot_password_view(request):
    """Forgot password view - generates 6-digit code and sends via email or SMS"""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()

        users = User.objects.none()
        identifier = ''

        if email:
            users = User.objects.filter(email__iexact=email)
            identifier = email
        elif phone:
            users = User.objects.filter(phone_number=phone)
            identifier = phone

        user = users.first()

        if user:
            PasswordResetToken.objects.filter(user=user, is_used=False).update(is_used=True)

            code = PasswordResetToken.generate_code()
            PasswordResetToken.objects.create(user=user, verification_code=code)

            if email:
                subject = 'Your Password Reset Code - Motor Spare Parts'
                html_message = render_to_string('users/password_reset_email.html', {
                    'user': user,
                    'code': code,
                })
                plain_message = f'Hi {user.username},\n\nYour password reset verification code is: {code}\n\nThis code expires in 10 minutes.\nIf you did not request this, please ignore this email.\n\n- Motor Spare Parts Team'
                send_mail(
                    subject, plain_message, settings.DEFAULT_FROM_EMAIL,
                    [user.email], html_message=html_message, fail_silently=False,
                )

            if phone and user.phone_number:
                sms_message = f'Your password reset code is: {code}\nIt expires in 10 minutes.\nDo not share this code.'
                send_sendafrica_sms(user.phone_number, sms_message)

            request.session['reset_identifier'] = identifier
            request.session['reset_by'] = 'email' if email else 'phone'
            messages.success(request, 'A verification code has been sent. Check your inbox or phone.')
            return redirect('verify_code')
        else:
            if email or phone:
                messages.success(request, 'If an account with that contact exists, a verification code has been sent.')
                return redirect('login')

    return render(request, 'users/forgot_password.html')


def verify_code_view(request):
    """View to enter the 6-digit verification code"""
    reset_identifier = request.session.get('reset_identifier')
    reset_by = request.session.get('reset_by', 'email')
    if not reset_identifier:
        messages.error(request, 'Please start the password reset process again.')
        return redirect('forgot_password')

    if request.method == 'POST':
        code = request.POST.get('code', '').strip()

        if reset_by == 'email':
            user = User.objects.filter(email__iexact=reset_identifier).first()
        else:
            user = User.objects.filter(phone_number=reset_identifier).first()

        if not user:
            messages.error(request, 'Something went wrong. Please try again.')
            return redirect('forgot_password')

        reset_token = PasswordResetToken.objects.filter(
            user=user, verification_code=code, is_used=False
        ).first()

        if reset_token and reset_token.is_valid():
            request.session['reset_token_id'] = reset_token.pk
            return redirect('set_new_password')
        else:
            messages.error(request, 'Invalid or expired verification code. Please try again.')

    return render(request, 'users/verify_code.html', {'identifier': reset_identifier, 'reset_by': reset_by})


def set_new_password_view(request):
    """View to set new password after verifying the code"""
    reset_identifier = request.session.get('reset_identifier')
    reset_token_id = request.session.get('reset_token_id')

    if not reset_identifier or not reset_token_id:
        messages.error(request, 'Please start the password reset process again.')
        return redirect('forgot_password')

    try:
        reset_token = PasswordResetToken.objects.get(pk=reset_token_id, is_used=False)
        user = reset_token.user
    except PasswordResetToken.DoesNotExist:
        messages.error(request, 'This session has expired. Please request a new code.')
        return redirect('forgot_password')

    if request.method == 'POST':
        form = SetNewPasswordForm(request.POST)
        if form.is_valid():
            new_password = form.cleaned_data['new_password']
            user.set_password(new_password)
            user.save()

            # Mark the token as used
            reset_token.is_used = True
            reset_token.save()

            # Clean up session
            request.session.pop('reset_identifier', None)
            request.session.pop('reset_by', None)
            request.session.pop('reset_token_id', None)

            messages.success(request, 'Your password has been reset successfully! You can now log in.')
            return redirect('login')
    else:
        form = SetNewPasswordForm()

    return render(request, 'users/set_new_password.html', {'form': form})
