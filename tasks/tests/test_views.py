import pytest
from django.test import Client
from django.urls import reverse
from tasks.models import Task
from django.utils import timezone
from datetime import timedelta


@pytest.mark.django_db
class TestTaskViews:
    """Test cases for template-based views"""
    
    @pytest.fixture
    def client(self):
        """Create test client"""
        return Client()
    
    @pytest.fixture
    def sample_task(self):
        """Create a sample task for testing"""
        return Task.objects.create(
            title="Sample Task",
            description="Sample description",
            status="pending"
        )
    
    def test_task_list_view_empty(self, client):
        """Test task list view with no tasks"""
        response = client.get('/')
        assert response.status_code == 200
        assert 'No Tasks Found' in response.content.decode()
    
    def test_task_list_view_with_tasks(self, client, sample_task):
        """Test task list view with tasks"""
        response = client.get('/')
        assert response.status_code == 200
        assert 'Sample Task' in response.content.decode()
    
    def test_task_list_view_filter_by_status(self, client):
        """Test filtering tasks by status"""
        Task.objects.create(title="Pending Task", status="pending")
        Task.objects.create(title="Completed Task", status="completed")
        
        response = client.get('/', {'status': 'pending'})
        assert response.status_code == 200
        content = response.content.decode()
        assert 'Pending Task' in content
        assert 'Completed Task' not in content
    
    def test_task_list_view_search(self, client):
        """Test searching tasks"""
        Task.objects.create(title="Python Task", description="Learn Django")
        Task.objects.create(title="JavaScript Task", description="Learn React")
        
        response = client.get('/', {'search': 'Python'})
        assert response.status_code == 200
        content = response.content.decode()
        assert 'Python Task' in content
        assert 'JavaScript Task' not in content
    
    def test_task_create_view_get(self, client):
        """Test GET request to create task view"""
        response = client.get('/create/')
        assert response.status_code == 200
        assert 'Create New Task' in response.content.decode()
    
    def test_task_create_view_post(self, client):
        """Test POST request to create task"""
        data = {
            'title': 'New Task',
            'description': 'New task description',
            'status': 'pending'
        }
        response = client.post('/create/', data)
        assert response.status_code == 302  # Redirect after creation
        assert Task.objects.count() == 1
        assert Task.objects.first().title == 'New Task'
    
    def test_task_create_view_post_without_title(self, client):
        """Test creating task without title fails"""
        data = {
            'description': 'Task without title',
            'status': 'pending'
        }
        response = client.post('/create/', data)
        assert Task.objects.count() == 0
    
    def test_task_update_view_get(self, client, sample_task):
        """Test GET request to update task view"""
        response = client.get(f'/update/{sample_task.id}/')
        assert response.status_code == 200
        assert 'Edit Task' in response.content.decode()
        assert sample_task.title in response.content.decode()
    
    def test_task_update_view_post(self, client, sample_task):
        """Test POST request to update task"""
        data = {
            'title': 'Updated Task',
            'description': 'Updated description',
            'status': 'completed'
        }
        response = client.post(f'/update/{sample_task.id}/', data)
        assert response.status_code == 302  # Redirect after update
        
        updated_task = Task.objects.get(pk=sample_task.id)
        assert updated_task.title == 'Updated Task'
        assert updated_task.status == 'completed'
    
    def test_task_update_view_nonexistent_task(self, client):
        """Test updating a task that doesn't exist"""
        response = client.get('/update/9999/')
        assert response.status_code == 302  # Redirect to list
    
    def test_task_delete_view(self, client, sample_task):
        """Test deleting a task"""
        response = client.get(f'/delete/{sample_task.id}/')
        assert response.status_code == 302  # Redirect after deletion
        assert Task.objects.count() == 0
    
    def test_task_delete_view_nonexistent_task(self, client):
        """Test deleting a task that doesn't exist"""
        response = client.get('/delete/9999/')
        assert response.status_code == 302  # Redirect to list