from django import forms


class PaymentForm(forms.Form):
    PAYMENT_METHOD_CHOICES = [
        ('mobile', 'Mobile Money (M-Pesa, Airtel, Tigo)'),
        ('card', 'Credit/Debit Card'),
        ('qr', 'QR Code'),
    ]
    
    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Payment Method'
    )
    phone_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '07XXXXXXXX',
            'id': 'phone_number'
        }),
        label='Phone Number'
    )
