from django.urls import path
from . import views

urlpatterns = [
    path('add/<int:product_id>/', views.add_review, name='add_review'),
    path('helpful/<int:review_id>/', views.mark_review_helpful, name='mark_review_helpful'),
]
