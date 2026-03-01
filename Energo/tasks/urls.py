from django.urls import path
from . import views

urlpatterns = [
    path('', views.task_list, name='task_list'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('task/<int:task_id>/', views.task_detail, name='task_detail'),
    path('task/create/', views.task_create, name='task_create'),
    path('task/<int:task_id>/edit/', views.task_edit, name='task_edit'),
    path('task/<int:task_id>/delete/', views.task_delete, name='task_delete'),  #Добавил удаление, а то неудобно 
    path('export/', views.task_export, name='task_export'),
]