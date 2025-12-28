import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import timedelta
from tasks.models import Task
import json


@pytest.mark.django_db
class TestTaskAPI:
    """Test cases for Task API endpoints"""
    
    @pytest.fixture
    def api_client(self):
        """Create API client for testing"""
        return APIClient()
    
    @pytest.fixture
    def sample_task(self):
        """Create a sample task for testing"""
        return Task.objects.create(
            title="Sample Task",
            description="Sample description",
            status="pending"
        )
    
    def test_list_tasks_empty(self, api_client):
        """Test listing tasks when database is empty"""
        response = api_client.get('/api/tasks/')
        assert response.status_code == status.HTTP_200_OK
        # Handle paginated response
        if isinstance(response.data, dict) and 'results' in response.data:
            assert len(response.data['results']) == 0
        else:
            assert len(response.data) == 0
    
    def test_list_tasks(self, api_client, sample_task):
        """Test listing all tasks"""
        response = api_client.get('/api/tasks/')
        assert response.status_code == status.HTTP_200_OK
        # Handle paginated response
        if isinstance(response.data, dict) and 'results' in response.data:
            assert len(response.data['results']) == 1
            assert response.data['results'][0]['title'] == "Sample Task"
        else:
            assert len(response.data) == 1
            assert response.data[0]['title'] == "Sample Task"
    
    def test_create_task(self, api_client):
        """Test creating a new task via API"""
        data = {
            'title': 'New Task',
            'description': 'New task description',
            'status': 'pending'
        }
        response = api_client.post('/api/tasks/', data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'New Task'
        assert Task.objects.count() == 1
    
    def test_create_task_without_title(self, api_client):
        """Test that creating task without title fails"""
        data = {
            'description': 'Task without title',
            'status': 'pending'
        }
        response = api_client.post('/api/tasks/', data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_create_task_with_due_date(self, api_client):
        """Test creating a task with due date"""
        due_date = (timezone.now() + timedelta(days=7)).isoformat()
        data = {
            'title': 'Task with due date',
            'due_date': due_date,
            'status': 'pending'
        }
        response = api_client.post('/api/tasks/', data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        assert 'due_date' in response.data
    
    def test_retrieve_task(self, api_client, sample_task):
        """Test retrieving a specific task"""
        response = api_client.get(f'/api/tasks/{sample_task.id}/')
        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == sample_task.title
        assert response.data['id'] == sample_task.id
    
    def test_retrieve_nonexistent_task(self, api_client):
        """Test retrieving a task that doesn't exist"""
        response = api_client.get('/api/tasks/9999/')
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_update_task_full(self, api_client, sample_task):
        """Test full update of a task (PUT)"""
        data = {
            'title': 'Updated Title',
            'description': 'Updated description',
            'status': 'completed'
        }
        response = api_client.put(
            f'/api/tasks/{sample_task.id}/',
            data,
            format='json'
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data['title'] == 'Updated Title'
        assert response.data['status'] == 'completed'
    
    def test_update_task_partial(self, api_client, sample_task):
        """Test partial update of a task (PATCH)"""
        data = {'status': 'in_progress'}
        response = api_client.patch(
            f'/api/tasks/{sample_task.id}/',
            data,
            format='json'
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.data['status'] == 'in_progress'
        assert response.data['title'] == sample_task.title
    
    def test_delete_task(self, api_client, sample_task):
        """Test deleting a task"""
        response = api_client.delete(f'/api/tasks/{sample_task.id}/')
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Task.objects.count() == 0
    
    def test_delete_nonexistent_task(self, api_client):
        """Test deleting a task that doesn't exist"""
        response = api_client.delete('/api/tasks/9999/')
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_filter_tasks_by_status(self, api_client):
        """Test filtering tasks by status"""
        Task.objects.create(title="Task 1", status="pending")
        Task.objects.create(title="Task 2", status="completed")
        Task.objects.create(title="Task 3", status="pending")
        
        response = api_client.get('/api/tasks/', {'status': 'pending'})
        assert response.status_code == status.HTTP_200_OK
        # Handle paginated response
        if isinstance(response.data, dict) and 'results' in response.data:
            assert len(response.data['results']) == 2
        else:
            assert len(response.data) == 2
    
    def test_search_tasks(self, api_client):
        """Test searching tasks by title or description"""
        Task.objects.create(title="Python Task", description="Learn Django")
        Task.objects.create(title="JavaScript Task", description="Learn React")
        
        response = api_client.get('/api/tasks/', {'search': 'Python'})
        assert response.status_code == status.HTTP_200_OK
        # Handle paginated response
        if isinstance(response.data, dict) and 'results' in response.data:
            assert len(response.data['results']) == 1
            assert response.data['results'][0]['title'] == "Python Task"
        else:
            assert len(response.data) == 1
            assert response.data[0]['title'] == "Python Task"
    
    def test_pending_tasks_endpoint(self, api_client):
        """Test custom endpoint for pending tasks"""
        Task.objects.create(title="Task 1", status="pending")
        Task.objects.create(title="Task 2", status="completed")
        Task.objects.create(title="Task 3", status="pending")
        
        response = api_client.get('/api/tasks/pending/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2
    
    def test_overdue_tasks_endpoint(self, api_client):
        """Test custom endpoint for overdue tasks"""
        past_date = timezone.now() - timedelta(days=1)
        future_date = timezone.now() + timedelta(days=1)
        
        Task.objects.create(title="Overdue 1", due_date=past_date, status="pending")
        Task.objects.create(title="Overdue 2", due_date=past_date, status="in_progress")
        Task.objects.create(title="Future", due_date=future_date, status="pending")
        Task.objects.create(title="Completed", due_date=past_date, status="completed")
        
        response = api_client.get('/api/tasks/overdue/')
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2