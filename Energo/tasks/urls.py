from django.urls import path
from . import views

urlpatterns = [
    path('', views.contract_list, name='contract_list'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('contract/<int:contract_id>/', views.contract_detail, name='contract_detail'),
    path('contract/create/', views.contract_create, name='contract_create'),
    path('contract/<int:contract_id>/edit/', views.contract_edit, name='contract_edit'),
    path('contract/<int:contract_id>/delete/', views.contract_delete, name='contract_delete'),
    path('contract/<int:contract_id>/print/', views.contract_print, name='contract_print'),
    path('export/', views.contract_export, name='contract_export'),
]