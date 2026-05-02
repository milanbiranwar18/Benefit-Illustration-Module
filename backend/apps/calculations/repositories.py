from typing import Optional
from .models import IllustrationRequest, IllustrationResult
from django.db import transaction

# Data Access Layer (Repository)
# The assignment specifically asks for a "Data access layer (repositories)"

def create_illustration_request(user, data, entry_age, annual_premium):
    """Saves the user's input into the database."""
    return IllustrationRequest.objects.create(
        user=user,
        entry_age=entry_age,
        annual_premium=annual_premium,
        status='pending',
        **data
    )

def save_illustration_results(request_obj, rows):
    """Bulk saves the year-by-year calculation results."""
    results = [
        IllustrationResult(request=request_obj, **row) 
        for row in rows
    ]
    
    with transaction.atomic():
        IllustrationResult.objects.bulk_create(results)
        request_obj.status = 'completed'
        request_obj.save()

def mark_request_failed(request_obj, error_message):
    """Marks a calculation as failed."""
    request_obj.status = 'failed'
    request_obj.error_message = str(error_message)
    request_obj.save()

def get_user_illustrations(user):
    """Retrieves all illustrations for a user."""
    return IllustrationRequest.objects.filter(user=user).order_by('-created_at')

def get_illustration_by_id(user, request_id):
    """Retrieves a specific illustration with its results."""
    try:
        return IllustrationRequest.objects.prefetch_related('results').get(id=request_id, user=user)
    except IllustrationRequest.DoesNotExist:
        return None
