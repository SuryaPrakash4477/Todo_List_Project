from django.urls import path
from . import views

urlpatterns = [
    # Template-based views
    path('', views.task_list_view, name='task-list-view'),
    path('create/', views.task_create_view, name='task-create-view'),
    path('update/<int:pk>/', views.task_update_view, name='task-update-view'),
    path('delete/<int:pk>/', views.task_delete_view, name='task-delete-view'),
]