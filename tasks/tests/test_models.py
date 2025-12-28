import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from tasks.models import Task


@pytest.mark.django_db
class TestTaskModel:
    """Test cases for Task model"""
    
    def test_create_task_with_required_fields(self):
        """Test creating a task with only required fields"""
        task = Task.objects.create(
            title="Test Task",
            status="pending"
        )
        assert task.id is not None
        assert task.title == "Test Task"
        assert task.status == "pending"
        assert task.description == ""
    
    def test_create_task_with_all_fields(self):
        """Test creating a task with all fields"""
        due_date = timezone.now() + timedelta(days=7)
        task = Task.objects.create(
            title="Complete Task",
            description="This is a test task",
            due_date=due_date,
            status="in_progress"
        )
        assert task.title == "Complete Task"
        assert task.description == "This is a test task"
        assert task.status == "in_progress"
        assert task.due_date == due_date
    
    def test_task_default_status(self):
        """Test that default status is 'pending'"""
        task = Task.objects.create(title="Test Task")
        assert task.status == "pending"
    
    def test_task_timestamps(self):
        """Test that created_at and updated_at are set automatically"""
        task = Task.objects.create(title="Test Task")
        assert task.created_at is not None
        assert task.updated_at is not None
    
    def test_task_str_representation(self):
        """Test string representation of task"""
        task = Task.objects.create(
            title="Test Task",
            status="completed"
        )
        assert str(task) == "Test Task (Completed)"
    
    def test_task_ordering(self):
        """Test that tasks are ordered by creation date (newest first)"""
        task1 = Task.objects.create(title="First Task")
        # Small delay to ensure different timestamps
        import time
        time.sleep(0.01)
        task2 = Task.objects.create(title="Second Task")
        time.sleep(0.01)
        task3 = Task.objects.create(title="Third Task")
        
        tasks = list(Task.objects.all())
        # Verify ordering (newest first: task3, task2, task1)
        assert tasks[0] == task3, f"Expected task3 at index 0, got {tasks[0]}"
        assert tasks[1] == task2, f"Expected task2 at index 1, got {tasks[1]}"
        assert tasks[2] == task1, f"Expected task1 at index 2, got {tasks[2]}"
    
    def test_is_overdue_property(self):
        """Test is_overdue property"""
        # Future due date - not overdue
        future_task = Task.objects.create(
            title="Future Task",
            due_date=timezone.now() + timedelta(days=1),
            status="pending"
        )
        assert future_task.is_overdue is False
        
        # Past due date - overdue
        overdue_task = Task.objects.create(
            title="Overdue Task",
            due_date=timezone.now() - timedelta(days=1),
            status="pending"
        )
        assert overdue_task.is_overdue is True
        
        # Completed task - not overdue even if past due date
        completed_task = Task.objects.create(
            title="Completed Task",
            due_date=timezone.now() - timedelta(days=1),
            status="completed"
        )
        assert completed_task.is_overdue is False
    
    def test_days_until_due_property(self):
        """Test days_until_due property"""
        # Use a fixed time to avoid timing issues
        from datetime import datetime
        now = timezone.now()
        due_date = now + timedelta(days=5)
        task = Task.objects.create(
            title="Test Task",
            due_date=due_date
        )
        # Allow for small timing differences (within 1 day)
        assert task.days_until_due is not None
        assert 4 <= task.days_until_due <= 5
    
    def test_task_validation_empty_title(self):
        """Test that empty title raises validation error"""
        with pytest.raises(ValidationError):
            task = Task(title="", status="pending")
            task.full_clean()
    
    def test_task_update(self):
        """Test updating a task"""
        task = Task.objects.create(title="Original Title")
        original_created_at = task.created_at
        
        task.title = "Updated Title"
        task.status = "completed"
        task.save()
        
        updated_task = Task.objects.get(pk=task.pk)
        assert updated_task.title == "Updated Title"
        assert updated_task.status == "completed"
        assert updated_task.created_at == original_created_at
        assert updated_task.updated_at > original_created_at
