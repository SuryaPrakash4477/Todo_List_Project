from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class Task(models.Model):
    """
    Model representing a task in the to-do list.
    
    Attributes:
        title: Short title of the task (max 200 chars)
        description: Detailed description of the task
        due_date: Date and time when the task is due
        status: Current status of the task
        created_at: Timestamp when task was created
        updated_at: Timestamp when task was last updated
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    title = models.CharField(
        max_length=200,
        help_text="Title of the task"
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed description of the task"
    )
    due_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Due date and time for the task"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text="Current status of the task"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the task was created"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the task was last updated"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Task'
        verbose_name_plural = 'Tasks'
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['due_date']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
    
    def clean(self):
        """Validate the task data"""
        if self.due_date and self.due_date < timezone.now():
            logger.warning(f"Task '{self.title}' has a due date in the past")
        
        if not self.title or not self.title.strip():
            raise ValidationError("Task title cannot be empty")
    
    def save(self, *args, **kwargs):
        """Override save to add logging"""
        is_new = self.pk is None
        self.full_clean()
        super().save(*args, **kwargs)
        
        if is_new:
            logger.info(f"New task created: {self.title} (ID: {self.pk})")
        else:
            logger.info(f"Task updated: {self.title} (ID: {self.pk})")
    
    def delete(self, *args, **kwargs):
        """Override delete to add logging"""
        task_id = self.pk
        task_title = self.title
        super().delete(*args, **kwargs)
        logger.info(f"Task deleted: {task_title} (ID: {task_id})")
    
    @property
    def is_overdue(self):
        """Check if the task is overdue"""
        if self.due_date and self.status != 'completed':
            return timezone.now() > self.due_date
        return False
    
    @property
    def days_until_due(self):
        """Calculate days until due date"""
        if self.due_date:
            delta = self.due_date - timezone.now()
            return delta.days
        return None