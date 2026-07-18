from django.urls import path
from . import views

urlpatterns = [
    path('', views.NotificationListView.as_view(), name='notification-list'),
    path('unread/', views.UnreadCountView.as_view(), name='notification-unread'),
    path('mark-read/', views.MarkReadView.as_view(), name='notification-mark-all-read'),
    path('<int:pk>/read/', views.MarkReadView.as_view(), name='notification-mark-read'),
]
