from django.urls import path
from . import views

urlpatterns = [
    path('', views.ReviewListCreateView.as_view(), name='review-list'),
    path('featured/', views.FeaturedReviewsView.as_view(), name='review-featured'),
    path('mine/', views.MyReviewsView.as_view(), name='review-mine'),
    path('<int:pk>/', views.ReviewDetailView.as_view(), name='review-detail'),
    path('<int:pk>/approve/', views.ApproveReviewView.as_view(), name='review-approve'),
]
