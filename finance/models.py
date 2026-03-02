from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class Fee(models.Model):
    """Student course fees"""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fees')
    course = models.ForeignKey('courses.Course', on_delete=models.CASCADE, related_name='fees')
    
    total_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created']
        unique_together = ['student', 'course']
    
    def __str__(self):
        return f"{self.student.username} - {self.course.title}"
    
    @property
    def balance(self):
        """Calculate remaining balance"""
        return self.total_fee - self.paid
    
    @property
    def is_paid(self):
        """Check if fully paid"""
        return self.balance <= 0
    
    @property
    def payment_percentage(self):
        """Calculate payment percentage"""
        if self.total_fee == 0:
            return 0
        return (self.paid / self.total_fee) * 100


class Payment(models.Model):
    """Payment transactions"""
    
    PAYMENT_METHOD_CHOICES = [
        ('mpesa', 'M-PESA'),
        ('bank', 'Bank Transfer'),
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    fee = models.ForeignKey(Fee, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='mpesa')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    reference = models.CharField(max_length=100, unique=True, blank=True)
    transaction_id = models.CharField(max_length=100, blank=True)
    payment_date = models.DateTimeField(default=timezone.now)
    
    notes = models.TextField(blank=True)
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-payment_date']
    
    def __str__(self):
        return f"Payment #{self.id} - {self.fee.student.username}"
    
    def save(self, *args, **kwargs):
        # Generate reference if not provided
        if not self.reference:
            import random
            import string
            self.reference = ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
        
        super().save(*args, **kwargs)
        
        # Update fee paid amount if payment is completed
        if self.status == 'completed':
            self.fee.paid += self.amount
            self.fee.save()