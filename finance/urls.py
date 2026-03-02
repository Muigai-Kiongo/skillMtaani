from django.urls import path
from . import views

urlpatterns = [
    path('fees/', views.fee_list, name='fee_list'),
    path('fees/<int:pk>/', views.fee_detail, name='fee_detail'),
    path('fees/<int:pk>/pay/', views.make_payment, name='make_payment'),
    path('payments/', views.payment_history, name='payment_history'),
    path('payments/<int:payment_id>/receipt/', views.download_receipt, name='download_receipt'),
]