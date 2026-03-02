from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

User = get_user_model()


class Course(models.Model):
    """Enhanced Course model with pricing, duration, and enrollment management"""
    
    DIFFICULTY_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    # Basic Information
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, help_text="Brief course summary")
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    
    # Pricing & Duration
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0.00,
        validators=[MinValueValidator(0)],
        help_text="Course price in KES"
    )
    duration_weeks = models.PositiveIntegerField(
        default=12,
        help_text="Course duration in weeks"
    )
    total_hours = models.PositiveIntegerField(
        default=40,
        help_text="Estimated total learning hours"
    )
    
    # Course Details
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='beginner')
    prerequisites = models.TextField(blank=True, help_text="Required knowledge or skills")
    what_you_learn = models.TextField(help_text="What students will learn (one per line)")
    requirements = models.TextField(blank=True, help_text="Course requirements (one per line)")
    target_audience = models.TextField(blank=True, help_text="Who this course is for (one per line)")
    
    # Enrollment Settings
    max_students = models.PositiveIntegerField(
        default=50,
        help_text="Maximum number of students allowed"
    )
    is_enrollment_open = models.BooleanField(default=True)
    enrollment_start_date = models.DateField(null=True, blank=True)
    enrollment_end_date = models.DateField(null=True, blank=True)
    
    # Status & Ownership
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    is_featured = models.BooleanField(default=False, help_text="Highlight this course on the landing page")
    is_published = models.BooleanField(default=False)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_courses')
    
    # Metadata
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created']
        
    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
    
    @property
    def enrolled_students_count(self):
        return self.enrollments.filter(status='active').count()
    
    @property
    def is_enrollment_available(self):
        """Check if enrollment is currently available"""
        if not self.is_enrollment_open:
            return False
        
        if self.enrolled_students_count >= self.max_students:
            return False
        
        now = timezone.now().date()
        if self.enrollment_start_date and now < self.enrollment_start_date:
            return False
        if self.enrollment_end_date and now > self.enrollment_end_date:
            return False
        
        return True
    
    @property
    def completion_rate(self):
        """Calculate average completion rate"""
        completed = self.enrollments.filter(status='completed').count()
        total = self.enrollments.count()
        if total == 0:
            return 0
        return round((completed / total) * 100, 2)


class Module(models.Model):
    """Course modules/sections"""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    duration_hours = models.PositiveIntegerField(default=5, help_text="Module duration in hours")
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order']
        unique_together = ['course', 'order']
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Lesson(models.Model):
    """Individual lessons within modules"""
    
    LESSON_TYPES = [
        ('video', 'Video'),
        ('reading', 'Reading Material'),
        ('quiz', 'Quiz'),
        ('assignment', 'Assignment'),
        ('live', 'Live Session'),
    ]
    
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    lesson_type = models.CharField(max_length=20, choices=LESSON_TYPES, default='video')
    content = models.TextField(help_text="Lesson content/description")
    video_url = models.URLField(blank=True, null=True, help_text="YouTube or Vimeo URL")
    duration_minutes = models.PositiveIntegerField(default=15, help_text="Lesson duration in minutes")
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    is_preview = models.BooleanField(default=False, help_text="Can be viewed without enrollment")
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order']
        unique_together = ['module', 'order']
    
    def __str__(self):
        return f"{self.module.title} - {self.title}"


class Resource(models.Model):
    """Downloadable course resources"""
    
    RESOURCE_TYPES = [
        ('pdf', 'PDF Document'),
        ('document', 'Document'),
        ('presentation', 'Presentation'),
        ('spreadsheet', 'Spreadsheet'),
        ('code', 'Code File'),
        ('other', 'Other'),
    ]
    
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='resources', null=True, blank=True)
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='resources', null=True, blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='resources', null=True, blank=True)
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES, default='pdf')
    file = models.FileField(upload_to='course_resources/')
    file_size = models.PositiveIntegerField(default=0, help_text="File size in KB")
    
    created = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created']
    
    def __str__(self):
        return self.title


class Assignment(models.Model):
    """Course assignments"""
    
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField()
    instructions = models.TextField(help_text="Step-by-step instructions")
    max_score = models.PositiveIntegerField(default=100)
    passing_score = models.PositiveIntegerField(default=70)
    due_days_after_start = models.PositiveIntegerField(
        default=7, 
        help_text="Days after lesson start to complete"
    )
    allow_late_submission = models.BooleanField(default=True)
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.lesson.title} - {self.title}"


class Exam(models.Model):
    """Course exams/quizzes"""
    
    EXAM_TYPES = [
        ('quiz', 'Quiz'),
        ('midterm', 'Midterm Exam'),
        ('final', 'Final Exam'),
        ('assessment', 'Assessment'),
    ]
    
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='exams')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='exams', null=True, blank=True)
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPES, default='quiz')
    duration_minutes = models.PositiveIntegerField(default=60, help_text="Exam duration in minutes")
    max_score = models.PositiveIntegerField(default=100)
    passing_score = models.PositiveIntegerField(default=70)
    max_attempts = models.PositiveIntegerField(default=3, help_text="Maximum number of attempts allowed")
    is_published = models.BooleanField(default=False)
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['created']
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Question(models.Model):
    """Exam questions"""
    
    QUESTION_TYPES = [
        ('multiple_choice', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('short_answer', 'Short Answer'),
        ('essay', 'Essay'),
    ]
    
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='multiple_choice')
    points = models.PositiveIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)
    
    # For multiple choice/true-false
    option_a = models.CharField(max_length=500, blank=True)
    option_b = models.CharField(max_length=500, blank=True)
    option_c = models.CharField(max_length=500, blank=True)
    option_d = models.CharField(max_length=500, blank=True)
    correct_answer = models.CharField(max_length=500, help_text="Correct answer or answer key")
    
    explanation = models.TextField(blank=True, help_text="Explanation shown after submission")
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.exam.title} - Q{self.order}"


class Enrollment(models.Model):
    """Student course enrollments - ONE ACTIVE ENROLLMENT AT A TIME"""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('dropped', 'Dropped'),
        ('suspended', 'Suspended'),
    ]
    
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    
    # Enrollment tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    enrolled_date = models.DateTimeField(auto_now_add=True)
    start_date = models.DateField(null=True, blank=True)
    expected_completion_date = models.DateField(null=True, blank=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    
    # Progress tracking
    progress_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    last_accessed = models.DateTimeField(null=True, blank=True)

    rating = models.PositiveIntegerField(
        null=True, 
        blank=True, 
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Course rating from 1 to 5"
    )
    
    # Certificate
    certificate_issued = models.BooleanField(default=False)
    certificate_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['student', 'course']
        ordering = ['-enrolled_date']
    
    def __str__(self):
        return f"{self.student.username} - {self.course.title}"
    
    def can_enroll(self):
        """Check if student can enroll (only one active course at a time)"""
        active_enrollments = Enrollment.objects.filter(
            student=self.student,
            status='active'
        ).exclude(id=self.id)
        
        return not active_enrollments.exists()
    
    def calculate_progress(self):
        """Calculate course completion progress"""
        total_lessons = Lesson.objects.filter(
            module__course=self.course,
            is_published=True
        ).count()
        
        if total_lessons == 0:
            return 0
        
        completed_lessons = LessonProgress.objects.filter(
            enrollment=self,
            is_completed=True
        ).count()
        
        progress = (completed_lessons / total_lessons) * 100
        self.progress_percentage = round(progress, 2)
        self.save()
        
        return self.progress_percentage
    
    def issue_certificate(self):
        """Issue certificate upon course completion"""
        if self.progress_percentage >= 100 and not self.certificate_issued:
            self.certificate_issued = True
            self.certificate_date = timezone.now()
            self.status = 'completed'
            self.completed_date = timezone.now()
            self.save()
            return True
        return False


class LessonProgress(models.Model):
    """Track individual lesson completion"""
    
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    
    is_completed = models.BooleanField(default=False)
    completed_date = models.DateTimeField(null=True, blank=True)
    time_spent_minutes = models.PositiveIntegerField(default=0)
    last_position = models.PositiveIntegerField(default=0, help_text="For video lessons: last watched position in seconds")
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['enrollment', 'lesson']
        ordering = ['lesson__order']
    
    def __str__(self):
        return f"{self.enrollment.student.username} - {self.lesson.title}"
    
    def mark_complete(self):
        """Mark lesson as completed"""
        if not self.is_completed:
            self.is_completed = True
            self.completed_date = timezone.now()
            self.save()
            
            # Update enrollment progress
            self.enrollment.calculate_progress()


class AssignmentSubmission(models.Model):
    """Student assignment submissions"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('graded', 'Graded'),
        ('returned', 'Returned for Revision'),
    ]
    
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='assignment_submissions')
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    
    submission_text = models.TextField(blank=True)
    submission_file = models.FileField(upload_to='assignment_submissions/', blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    submitted_date = models.DateTimeField(null=True, blank=True)
    graded_date = models.DateTimeField(null=True, blank=True)
    
    score = models.PositiveIntegerField(null=True, blank=True)
    feedback = models.TextField(blank=True)
    graded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='graded_assignments')
    
    attempt_number = models.PositiveIntegerField(default=1)
    
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-submitted_date']
        unique_together = ['enrollment', 'assignment', 'attempt_number']
    
    def __str__(self):
        return f"{self.enrollment.student.username} - {self.assignment.title}"
    
    @property
    def is_passed(self):
        if self.score is None:
            return False
        return self.score >= self.assignment.passing_score


class ExamAttempt(models.Model):
    """Student exam attempts"""
    
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('submitted', 'Submitted'),
        ('graded', 'Graded'),
    ]
    
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='exam_attempts')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='attempts')
    
    attempt_number = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    time_taken_minutes = models.PositiveIntegerField(default=0)
    
    score = models.PositiveIntegerField(default=0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    
    class Meta:
        ordering = ['-started_at']
        unique_together = ['enrollment', 'exam', 'attempt_number']
    
    def __str__(self):
        return f"{self.enrollment.student.username} - {self.exam.title} (Attempt {self.attempt_number})"
    
    @property
    def is_passed(self):
        return self.score >= self.exam.passing_score


class Answer(models.Model):
    """Student answers to exam questions"""
    
    exam_attempt = models.ForeignKey(ExamAttempt, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    
    answer_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    points_earned = models.PositiveIntegerField(default=0)
    
    answered_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['exam_attempt', 'question']
    
    def __str__(self):
        return f"{self.exam_attempt.enrollment.student.username} - Q{self.question.order}"