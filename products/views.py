from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from .models import Product, Category, ProductImage
from .forms import ProductForm, ProductImageForm, CategoryForm


class ProductViewSet(viewsets.ModelViewSet):
    """API ViewSet for products"""
    queryset = Product.objects.filter(
        is_approved=True, status='available'
    ).select_related('seller', 'category').prefetch_related('images')
    permission_classes = [AllowAny]


@login_required
def seller_products(request):
    """Seller's products list view"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except:
        return redirect('seller_register')
    
    products = Product.objects.filter(seller=seller).select_related('category').prefetch_related('images')
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'products': products,
        'search_query': search_query,
    }
    return render(request, 'sellers/products.html', context)


@login_required
def add_product(request):
    """Add product view for sellers"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except:
        return redirect('seller_register')
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = seller
            product.save()
            
            # Handle product images
            images = request.FILES.getlist('images')
            for i, image in enumerate(images):
                ProductImage.objects.create(
                    product=product,
                    image=image,
                    is_primary=(i == 0),
                    order=i
                )
            
            messages.success(request, 'Product added successfully!')
            return redirect('seller_products')
    else:
        form = ProductForm()
    
    context = {'form': form}
    return render(request, 'sellers/add_product.html', context)


@login_required
def edit_product(request, product_id):
    """Edit product view for sellers"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    product = get_object_or_404(Product, id=product_id, seller=request.user.seller_profile)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('seller_products')
    else:
        form = ProductForm(instance=product)
    
    context = {'form': form, 'product': product}
    return render(request, 'sellers/edit_product.html', context)


@login_required
def delete_product(request, product_id):
    """Delete product view for sellers"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    product = get_object_or_404(Product, id=product_id, seller=request.user.seller_profile)
    product.delete()
    messages.success(request, 'Product deleted successfully!')
    return redirect('seller_products')


@login_required
def manage_categories(request):
    """Manage categories view (admin only)"""
    if not request.user.is_admin:
        messages.error(request, 'Access denied. Admin account required.')
        return redirect('home')
    
    categories = Category.objects.all()
    
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Category added successfully!')
            return redirect('manage_categories')
    else:
        form = CategoryForm()
    
    context = {
        'categories': categories,
        'form': form,
    }
    return render(request, 'adminpanel/categories.html', context)
