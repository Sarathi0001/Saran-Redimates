from django.contrib import admin
from django.urls import path
from login import views as lg
from product import views as pro
from saleinvoice import views as si
from salesdata import views as sd

urlpatterns = [
    path('', lg.user_login),
    path('logout/', lg.user_logout, name='logout'),

    path('product/', pro.index, name='product_home'),
    path('product/add/', pro.add, name='add_product'),
    path('product/edit/<int:product_id>/', pro.edit, name='edit_product'),

    path('sale-invoice/', si.index),
    path('sale-invoice/<int:bill_no>/', si.edit),

    path('sales-data/', sd.index),
]

