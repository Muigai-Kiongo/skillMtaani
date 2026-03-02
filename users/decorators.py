from django.contrib import messages
from django.shortcuts import redirect
from functools import wraps


def student_required(function):
    """Decorator to ensure user is a student"""
    @wraps(function)
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_student:
            return function(request, *args, **kwargs)
        else:
            messages.error(request, 'You must be a student to access this page.')
            return redirect('home')
    return wrap


def instructor_required(function):
    """Decorator to ensure user is an instructor"""
    @wraps(function)
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_instructor:
            return function(request, *args, **kwargs)
        else:
            messages.error(request, 'You must be an instructor to access this page.')
            return redirect('home')
    return wrap


def admin_required(function):
    """Decorator to ensure user is an admin/staff"""
    @wraps(function)
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
            return function(request, *args, **kwargs)
        else:
            messages.error(request, 'You must be an administrator to access this page.')
            return redirect('home')
    return wrap