from django import forms
from .models import Product, Category, ProductImage


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'description', 'price', 'original_price', 'condition', 'status', 'brand', 'model', 'year', 'part_number', 'compatibility', 'quantity', 'is_featured']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select glassmorphism-input'}),
            'name': forms.TextInput(attrs={'class': 'form-control glassmorphism-input'}),
            'description': forms.Textarea(attrs={'class': 'form-control glassmorphism-input', 'rows': 5}),
            'price': forms.NumberInput(attrs={'class': 'form-control glassmorphism-input', 'step': '0.01'}),
            'original_price': forms.NumberInput(attrs={'class': 'form-control glassmorphism-input', 'step': '0.01'}),
            'condition': forms.Select(attrs={'class': 'form-select glassmorphism-input'}),
            'status': forms.Select(attrs={'class': 'form-select glassmorphism-input'}),
            'brand': forms.TextInput(attrs={'class': 'form-control glassmorphism-input'}),
            'model': forms.TextInput(attrs={'class': 'form-control glassmorphism-input'}),
            'year': forms.NumberInput(attrs={'class': 'form-control glassmorphism-input'}),
            'part_number': forms.TextInput(attrs={'class': 'form-control glassmorphism-input'}),
            'compatibility': forms.Textarea(attrs={'class': 'form-control glassmorphism-input', 'rows': 3}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control glassmorphism-input'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ProductImageForm(forms.ModelForm):
    class Meta:
        model = ProductImage
        fields = ['image', 'is_primary']
        widgets = {
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_primary': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description', 'icon']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., fa-car'}),
        }
