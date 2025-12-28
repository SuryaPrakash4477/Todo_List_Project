# ============================================================
# FILE: tasks/serializers.py
# ============================================================
from rest_framework import serializers
from .models import Task
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class TaskSerializer(serializers.ModelSerializer):
    """
    Serializer for Task model.
    Handles validation and serialization of task data.
    """
    
    is_overdue = serializers.ReadOnlyField()
    days_until_due = serializers.ReadOnlyField()
    
    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'due_date',
            'status',
            'created_at',
            'updated_at',
            'is_overdue',
            'days_until_due'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_title(self, value):
        """Validate that title is not empty"""
        if not value or not value.strip():
            logger.error("Validation failed: Empty task title")
            raise serializers.ValidationError("Title cannot be empty")
        return value.strip()
    
    def validate_due_date(self, value):
        """Validate that due date is not in the past for new tasks"""
        if value and value < timezone.now():
            logger.warning(f"Task due date is in the past: {value}")
        return value
    
    def validate_status(self, value):
        """Validate status field"""
        valid_statuses = ['pending', 'in_progress', 'completed', 'cancelled']
        if value not in valid_statuses:
            logger.error(f"Invalid status provided: {value}")
            raise serializers.ValidationError(
                f"Status must be one of: {', '.join(valid_statuses)}"
            )
        return value
    
    def create(self, validated_data):
        """Create a new task with logging"""
        logger.info(f"Creating new task: {validated_data.get('title')}")
        try:
            task = Task.objects.create(**validated_data)
            logger.info(f"Task created successfully: {task.title} (ID: {task.id})")
            return task
        except Exception as e:
            logger.error(f"Error creating task: {str(e)}")
            raise
    
    def update(self, instance, validated_data):
        """Update an existing task with logging"""
        logger.info(f"Updating task: {instance.title} (ID: {instance.id})")
        try:
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()
            logger.info(f"Task updated successfully: {instance.title} (ID: {instance.id})")
            return instance
        except Exception as e:
            logger.error(f"Error updating task {instance.id}: {str(e)}")
            raise


class TaskListSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer for listing tasks.
    Only includes essential fields for better performance.
    """
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'status', 'due_date', 'is_overdue']