from django import forms
from users.models import User
from .models import Seller


class SellerRegistrationForm(forms.ModelForm):
    full_name = forms.CharField(max_length=200, required=True, widget=forms.TextInput(attrs={'class': 'form-control glassmorphism-input', 'placeholder': 'Enter your full name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control glassmorphism-input', 'placeholder': 'Enter your email'}))
    phone_number = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={'class': 'form-control glassmorphism-input', 'placeholder': 'Enter your phone number'}))
    profile_image = forms.ImageField(required=False, widget=forms.FileInput(attrs={'class': 'form-control glassmorphism-input'}))
    business_type = forms.ChoiceField(choices=[
        ('individual', 'Individual Seller'),
        ('retailer', 'Retail Store'),
        ('wholesaler', 'Wholesaler'),
        ('distributor', 'Distributor'),
        ('manufacturer', 'Manufacturer'),
    ], required=True, widget=forms.Select(attrs={'class': 'form-select glassmorphism-input'}))
    password = forms.CharField(max_length=128, required=True, widget=forms.PasswordInput(attrs={'class': 'form-control glassmorphism-input', 'placeholder': 'Create password'}))
    confirm_password = forms.CharField(max_length=128, required=True, widget=forms.PasswordInput(attrs={'class': 'form-control glassmorphism-input', 'placeholder': 'Confirm password'}))

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    class Meta:
        model = Seller
        fields = ['business_name', 'business_description', 'shop_address', 'shop_city', 'shop_country', 'latitude', 'longitude']
        widgets = {
            'business_name': forms.TextInput(attrs={'class': 'form-control glassmorphism-input'}),
            'business_description': forms.Textarea(attrs={'class': 'form-control glassmorphism-input', 'rows': 3}),
            'shop_address': forms.Textarea(attrs={'class': 'form-control glassmorphism-input', 'rows': 2}),
            'shop_city': forms.TextInput(attrs={'class': 'form-control glassmorphism-input'}),
            'shop_country': forms.TextInput(attrs={'class': 'form-control glassmorphism-input'}),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        existing_users = User.objects.filter(email__iexact=email)
        if self.user and self.user.is_authenticated:
            existing_users = existing_users.exclude(pk=self.user.pk)
        if email and existing_users.exists():
            raise forms.ValidationError('This email is already registered.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError('Passwords do not match.')

        if password and len(password) < 8:
            raise forms.ValidationError('Password must be at least 8 characters long.')

        return cleaned_data


class SellerProfileForm(forms.ModelForm):
    class Meta:
        model = Seller
        fields = ['business_name', 'business_description', 'shop_address', 'shop_city', 'shop_country', 'latitude', 'longitude']
        widgets = {
            'business_name': forms.TextInput(attrs={'class': 'form-control'}),
            'business_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'shop_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'shop_city': forms.TextInput(attrs={'class': 'form-control'}),
            'shop_country': forms.TextInput(attrs={'class': 'form-control'}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control', 'step': 'any'}),
        }
