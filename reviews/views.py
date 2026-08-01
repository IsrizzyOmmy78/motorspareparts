from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from products.models import Product
from orders.models import Order
from .models import Review, ReviewHelpful
from .forms import ReviewForm


@login_required
def add_review(request, product_id):
    """Add review for a product"""
    product = get_object_or_404(
        Product.objects.select_related('seller', 'category').prefetch_related('images'),
        id=product_id
    )
    
    # Check if user has purchased this product
    has_purchased = Order.objects.filter(
        user=request.user,
        items__product=product
    ).exists()
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.is_verified_purchase = has_purchased
            review.save()
            
            messages.success(request, 'Review submitted successfully!')
            return redirect('product_detail', product_id=product.id)
    else:
        form = ReviewForm()
    
    context = {
        'form': form,
        'product': product,
        'has_purchased': has_purchased,
    }
    return render(request, 'buyers/add_review.html', context)


@login_required
def mark_review_helpful(request, review_id):
    """Mark review as helpful"""
    review = get_object_or_404(Review, id=review_id)
    
    helpful_vote, created = ReviewHelpful.objects.get_or_create(
        review=review,
        user=request.user
    )
    
    if created:
        review.helpful_count += 1
        review.save()
        messages.success(request, 'Review marked as helpful!')
    else:
        messages.info(request, 'You have already marked this review as helpful.')
    
    return redirect('product_detail', product_id=review.product.id)
