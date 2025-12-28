# ============================================================
# FILE: tasks/views.py
# ============================================================
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from .models import Task
from .serializers import TaskSerializer, TaskListSerializer
import logging

logger = logging.getLogger(__name__)


# ============================================================
# REST API ViewSets
# ============================================================

class TaskViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Task API endpoints.
    Provides CRUD operations for tasks via REST API.
    
    Endpoints:
        GET    /api/tasks/          - List all tasks
        POST   /api/tasks/          - Create a new task
        GET    /api/tasks/{id}/     - Retrieve a specific task
        PUT    /api/tasks/{id}/     - Update a task (full)
        PATCH  /api/tasks/{id}/     - Update a task (partial)
        DELETE /api/tasks/{id}/     - Delete a task
        GET    /api/tasks/pending/  - List pending tasks
        GET    /api/tasks/overdue/  - List overdue tasks
    """
    
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    
    def get_serializer_class(self):
        """Use lightweight serializer for list action"""
        if self.action == 'list':
            return TaskListSerializer
        return TaskSerializer
    
    def list(self, request, *args, **kwargs):
        """List all tasks with optional filtering"""
        try:
            queryset = self.filter_queryset(self.get_queryset())
            
            # Apply filters from query parameters
            status_filter = request.query_params.get('status', None)
            if status_filter:
                queryset = queryset.filter(status=status_filter)
            
            search = request.query_params.get('search', None)
            if search:
                queryset = queryset.filter(
                    Q(title__icontains=search) | Q(description__icontains=search)
                )
            
            page = self.paginate_queryset(queryset)
            if page is not None:
                serializer = self.get_serializer(page, many=True)
                logger.info(f"Retrieved {len(page)} tasks (paginated)")
                return self.get_paginated_response(serializer.data)
            
            serializer = self.get_serializer(queryset, many=True)
            logger.info(f"Retrieved {queryset.count()} tasks")
            return Response(serializer.data)
            
        except Exception as e:
            logger.error(f"Error listing tasks: {str(e)}")
            return Response(
                {'error': 'Failed to retrieve tasks'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def create(self, request, *args, **kwargs):
        """Create a new task"""
        try:
            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)
            logger.info(f"Task created via API: {serializer.data['title']}")
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            logger.error(f"Error creating task: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def retrieve(self, request, *args, **kwargs):
        """Retrieve a specific task"""
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            logger.info(f"Task retrieved via API: ID {instance.id}")
            return Response(serializer.data)
        except Http404:
            logger.warning(f"Task not found: ID {kwargs.get('pk')}")
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Error retrieving task: {str(e)}")
            return Response(
                {'error': 'Failed to retrieve task'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def update(self, request, *args, **kwargs):
        """Update a task (full update)"""
        try:
            partial = kwargs.pop('partial', False)
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=partial)
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)
            logger.info(f"Task updated via API: ID {instance.id}")
            return Response(serializer.data)
        except Http404:
            logger.warning(f"Task not found for update: ID {kwargs.get('pk')}")
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Error updating task: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    def destroy(self, request, *args, **kwargs):
        """Delete a task"""
        try:
            instance = self.get_object()
            task_id = instance.id
            self.perform_destroy(instance)
            logger.info(f"Task deleted via API: ID {task_id}")
            return Response(
                {'message': 'Task deleted successfully'},
                status=status.HTTP_204_NO_CONTENT
            )
        except Http404:
            logger.warning(f"Task not found for deletion: ID {kwargs.get('pk')}")
            return Response(
                {'error': 'Task not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Error deleting task: {str(e)}")
            return Response(
                {'error': 'Failed to delete task'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Get all pending tasks"""
        try:
            queryset = self.get_queryset().filter(status='pending')
            serializer = self.get_serializer(queryset, many=True)
            logger.info(f"Retrieved {queryset.count()} pending tasks")
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error retrieving pending tasks: {str(e)}")
            return Response(
                {'error': 'Failed to retrieve pending tasks'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get all overdue tasks"""
        try:
            from django.utils import timezone
            queryset = self.get_queryset().filter(
                due_date__lt=timezone.now(),
                status__in=['pending', 'in_progress']
            )
            serializer = self.get_serializer(queryset, many=True)
            logger.info(f"Retrieved {queryset.count()} overdue tasks")
            return Response(serializer.data)
        except Exception as e:
            logger.error(f"Error retrieving overdue tasks: {str(e)}")
            return Response(
                {'error': 'Failed to retrieve overdue tasks'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


# ============================================================
# Template-based Views
# ============================================================

def task_list_view(request):
    """
    Display list of all tasks using templates.
    Supports filtering and pagination.
    """
    try:
        tasks = Task.objects.all()
        
        # Apply filters
        status_filter = request.GET.get('status', '')
        if status_filter:
            tasks = tasks.filter(status=status_filter)
        
        search = request.GET.get('search', '')
        if search:
            tasks = tasks.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )
        
        # Pagination
        paginator = Paginator(tasks, 10)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        logger.info(f"Task list view accessed, showing {len(page_obj)} tasks")
        
        context = {
            'page_obj': page_obj,
            'status_filter': status_filter,
            'search': search,
            'status_choices': Task.STATUS_CHOICES,
        }
        return render(request, 'tasks/task_list.html', context)
        
    except Exception as e:
        logger.error(f"Error in task list view: {str(e)}")
        messages.error(request, "An error occurred while loading tasks")
        return render(request, 'tasks/task_list.html', {'page_obj': None})


def task_create_view(request):
    """Create a new task using template form"""
    try:
        if request.method == 'POST':
            title = request.POST.get('title', '').strip()
            description = request.POST.get('description', '').strip()
            due_date_str = request.POST.get('due_date', None)
            status_val = request.POST.get('status', 'pending')
            
            if not title:
                messages.error(request, "Title is required")
                return render(request, 'tasks/task_form.html', {
                    'status_choices': Task.STATUS_CHOICES
                })
            
            # Parse and convert datetime string to timezone-aware datetime
            due_date = None
            if due_date_str:
                try:
                    from django.utils.dateparse import parse_datetime
                    from django.utils import timezone as tz
                    from datetime import datetime
                    # Parse the datetime string (format: YYYY-MM-DDTHH:MM from datetime-local input)
                    # Try parse_datetime first (handles ISO format)
                    naive_dt = parse_datetime(due_date_str)
                    # If that fails, try parsing manually
                    if not naive_dt:
                        try:
                            naive_dt = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M')
                        except ValueError:
                            naive_dt = datetime.strptime(due_date_str, '%Y-%m-%dT%H:%M:%S')
                    if naive_dt:
                        # Make it timezone-aware
                        due_date = tz.make_aware(naive_dt)
                except (ValueError, TypeError) as e:
                    logger.warning(f"Invalid due_date format: {due_date_str}, error: {str(e)}")
                    messages.error(request, "Invalid date format. Please use the date picker.")
                    return render(request, 'tasks/task_form.html', {
                        'status_choices': Task.STATUS_CHOICES
                    })
            
            task = Task.objects.create(
                title=title,
                description=description,
                due_date=due_date,
                status=status_val
            )
            
            logger.info(f"Task created via web form: {task.title} (ID: {task.id})")
            messages.success(request, f"Task '{task.title}' created successfully!")
            return redirect('task-list-view')
        
        context = {
            'status_choices': Task.STATUS_CHOICES,
            'action': 'Create'
        }
        return render(request, 'tasks/task_form.html', context)
        
    except Exception as e:
        logger.error(f"Error creating task via web form: {str(e)}")
        messages.error(request, f"Error creating task: {str(e)}")
        return render(request, 'tasks/task_form.html', {
            'status_choices': Task.STATUS_CHOICES
        })


def task_update_view(request, pk):
    """Update an existing task using template form"""
    try:
        task = get_object_or_404(Task, pk=pk)
        
        if request.method == 'POST':
            task.title = request.POST.get('title', '').strip()
            task.description = request.POST.get('description', '').strip()
            due_date_str = request.POST.get('due_date', None)
            status_val = request.POST.get('status', 'pending')
            
            # Parse and convert datetime string to timezone-aware datetime
            due_date = None
            if due_date_str:
                try:
                    from django.utils.dateparse import parse_datetime
                    from django.utils import timezone as tz
                    # Parse the datetime string (format: YYYY-MM-DDTHH:MM)
                    naive_dt = parse_datetime(due_date_str)
                    if naive_dt:
                        # Make it timezone-aware
                        due_date = tz.make_aware(naive_dt)
                except (ValueError, TypeError) as e:
                    logger.warning(f"Invalid due_date format: {due_date_str}, error: {str(e)}")
                    messages.error(request, "Invalid date format. Please use the date picker.")
                    return render(request, 'tasks/task_form.html', {
                        'task': task,
                        'status_choices': Task.STATUS_CHOICES
                    })
            
            task.due_date = due_date
            task.status = status_val
            
            if not task.title:
                messages.error(request, "Title is required")
                return render(request, 'tasks/task_form.html', {
                    'task': task,
                    'status_choices': Task.STATUS_CHOICES
                })
            
            task.save()
            logger.info(f"Task updated via web form: {task.title} (ID: {task.id})")
            messages.success(request, f"Task '{task.title}' updated successfully!")
            return redirect('task-list-view')
        
        context = {
            'task': task,
            'status_choices': Task.STATUS_CHOICES,
            'action': 'Update'
        }
        return render(request, 'tasks/task_form.html', context)
        
    except Task.DoesNotExist:
        logger.warning(f"Task not found for update: ID {pk}")
        messages.error(request, "Task not found")
        return redirect('task-list-view')
    except Exception as e:
        logger.error(f"Error updating task via web form: {str(e)}")
        messages.error(request, f"Error updating task: {str(e)}")
        return redirect('task-list-view')


def task_delete_view(request, pk):
    """Delete a task"""
    try:
        task = get_object_or_404(Task, pk=pk)
        task_title = task.title
        task.delete()
        logger.info(f"Task deleted via web form: {task_title} (ID: {pk})")
        messages.success(request, f"Task '{task_title}' deleted successfully!")
    except Task.DoesNotExist:
        logger.warning(f"Task not found for deletion: ID {pk}")
        messages.error(request, "Task not found")
    except Exception as e:
        logger.error(f"Error deleting task via web form: {str(e)}")
        messages.error(request, f"Error deleting task: {str(e)}")
    
    return redirect('task-list-view')