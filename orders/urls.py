from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('profile/', views.profile, name='profile'),
    path('orders/create/', views.order_create, name='order_create'),
    path('orders/<int:pk>/delete/', views.order_delete, name='order_delete'),

    path('superadmin/', views.admin_panel, name='admin_panel'),
    path('superadmin/orders/<int:pk>/', views.admin_order_detail, name='admin_order_detail'),
    path('superadmin/categories/', views.admin_categories, name='admin_categories'),
    path('superadmin/categories/<int:pk>/delete/', views.admin_category_delete,
         name='admin_category_delete'),
]
