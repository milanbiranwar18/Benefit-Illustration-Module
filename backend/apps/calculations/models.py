"""
Database models for the calculations app.

IllustrationRequest  – stores validated inputs (one per API call)
IllustrationResult   – stores each row of the output table
"""
import uuid
from django.db import models
from django.conf import settings


class IllustrationRequest(models.Model):
    """Persisted record of a single illustration request."""

    FREQUENCY_CHOICES = [
        ('annual', 'Annual'),
        ('semi_annual', 'Semi-Annual'),
        ('quarterly', 'Quarterly'),
        ('monthly', 'Monthly'),
    ]
    POLICY_TYPE_CHOICES = [
        ('endowment', 'Endowment'),
        ('money_back', 'Money Back'),
        ('term', 'Term'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='illustration_requests',
        db_index=True,
    )

    # Policy inputs (non-sensitive)
    dob = models.DateField()
    policy_start_date = models.DateField()
    sum_assured = models.DecimalField(max_digits=14, decimal_places=2)
    policy_term = models.PositiveSmallIntegerField()
    premium_paying_term = models.PositiveSmallIntegerField()
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    policy_type = models.CharField(max_length=20, choices=POLICY_TYPE_CHOICES)
    riders = models.JSONField(default=list, blank=True)

    # Computed summary
    entry_age = models.PositiveSmallIntegerField(null=True, blank=True)
    annual_premium = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', db_index=True)
    error_message = models.TextField(blank=True, default='')

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'illustration_requests'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at'], name='idx_illus_req_user_created'),
            models.Index(fields=['status'], name='idx_illus_req_status'),
        ]

    def __str__(self):
        return f'IllustrationRequest({self.id}) – {self.policy_type} – {self.user_id}'


class IllustrationResult(models.Model):
    """One row in the output illustration table."""

    request = models.ForeignKey(
        IllustrationRequest,
        on_delete=models.CASCADE,
        related_name='results',
        db_index=True,
    )
    year = models.PositiveSmallIntegerField()
    age = models.PositiveSmallIntegerField()
    annual_premium = models.DecimalField(max_digits=14, decimal_places=2)
    installment_premium = models.DecimalField(max_digits=14, decimal_places=2)
    total_premium_paid = models.DecimalField(max_digits=14, decimal_places=2)
    simple_reversionary_bonus = models.DecimalField(max_digits=14, decimal_places=2)
    total_bonus_accrued = models.DecimalField(max_digits=14, decimal_places=2)
    death_benefit = models.DecimalField(max_digits=14, decimal_places=2)
    guaranteed_surrender_value = models.DecimalField(max_digits=14, decimal_places=2)
    special_surrender_value = models.DecimalField(max_digits=14, decimal_places=2)
    maturity_benefit = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    class Meta:
        db_table = 'illustration_results'
        unique_together = [('request', 'year')]
        ordering = ['year']
        indexes = [
            models.Index(fields=['request', 'year'], name='idx_illus_res_req_year'),
        ]

    def __str__(self):
        return f'Year {self.year} – {self.request_id}'
