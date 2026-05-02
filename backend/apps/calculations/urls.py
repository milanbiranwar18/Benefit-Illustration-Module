from django.urls import path
from .views import CalculateView, IllustrationListView, IllustrationDetailView

urlpatterns = [
    path('calculate/', CalculateView.as_view(), name='calculate'),
    path('illustrations/', IllustrationListView.as_view(), name='illustration-list'),
    path('illustrations/<uuid:pk>/', IllustrationDetailView.as_view(), name='illustration-detail'),
]
