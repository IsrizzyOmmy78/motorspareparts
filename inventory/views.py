from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q
from products.models import Product
from .models import Inventory, InventoryLog
from .forms import InventoryForm


@login_required
def manage_inventory(request):
    """Manage inventory view for sellers - shows low stock and out of stock products"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    try:
        seller = request.user.seller_profile
    except:
        return redirect('seller_register')
    
    low_stock_threshold = 10
    total_products = Product.objects.filter(seller=seller).count()
    low_stock_products = Product.objects.filter(
        seller=seller, quantity__lte=low_stock_threshold, quantity__gt=0
    ).select_related('category')
    out_of_stock_products = Product.objects.filter(
        seller=seller, quantity=0
    ).select_related('category')
    
    context = {
        'total_products': total_products,
        'low_stock_products': low_stock_products,
        'out_of_stock_products': out_of_stock_products,
        'low_stock_threshold': low_stock_threshold,
    }
    return render(request, 'sellers/inventory.html', context)


@login_required
def update_inventory(request, product_id):
    """Update inventory for a product"""
    if not request.user.is_seller:
        messages.error(request, 'Access denied. Seller account required.')
        return redirect('home')
    
    product = get_object_or_404(Product, id=product_id, seller=request.user.seller_profile)
    inventory, created = Inventory.objects.get_or_create(
        product=product,
        seller=request.user.seller_profile
    )
    
    if request.method == 'POST':
        form = InventoryForm(request.POST, instance=inventory)
        if form.is_valid():
            previous_quantity = inventory.quantity
            updated_inventory = form.save()
            
            # Log the change
            action = 'adjusted'
            if updated_inventory.quantity > previous_quantity:
                action = 'added'
            elif updated_inventory.quantity < previous_quantity:
                action = 'removed'
            
            InventoryLog.objects.create(
                inventory=updated_inventory,
                action=action,
                quantity=updated_inventory.quantity - previous_quantity,
                previous_quantity=previous_quantity,
                new_quantity=updated_inventory.quantity
            )
            
            # Update product quantity
            product.quantity = updated_inventory.quantity
            if product.quantity == 0:
                product.status = 'out_of_stock'
            product.save()
            
            messages.success(request, 'Inventory updated successfully!')
            return redirect('manage_inventory')
    else:
        form = InventoryForm(instance=inventory)
    
    context = {
        'form': form,
        'product': product,
        'inventory': inventory,
    }
    return render(request, 'sellers/update_inventory.html', context)
