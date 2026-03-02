from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

# Remove or comment out the Enrollment model if it exists here
# The Enrollment model is now in courses/models.py

# If you have other student-specific models, keep them here
# For example:

class StudentNote(models.Model):
    """Student's personal notes for lessons"""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='student_notes')
    lesson = models.ForeignKey('courses.Lesson', on_delete=models.CASCADE)
    note_text = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created']
        unique_together = ['student', 'lesson']
    
    def __str__(self):
        return f"{self.student.username} - {self.lesson.title}"


class StudentBookmark(models.Model):
    """Bookmarked lessons for quick access"""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    lesson = models.ForeignKey('courses.Lesson', on_delete=models.CASCADE)
    created = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created']
        unique_together = ['student', 'lesson']
    
    def __str__(self):
        return f"{self.student.username} - {self.lesson.title}"