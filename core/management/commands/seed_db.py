import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction

# Import your models
from courses.models import Course, Module, Lesson, Enrollment, LessonProgress
from finance.models import Fee, Payment

User = get_user_model()

class Command(BaseCommand):
    help = "Seeds the database with Dawanks Automotive sample data"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING("Starting database seeding process..."))

        # --- 1. CREATE USERS ---
        self.stdout.write("Creating Users (Admin, Instructors, Students)...")
        
        # Admin
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@dawanks.com", "admin123")
        
        # Instructors
        instructors_data = [
            ("david_kin", "David", "Kinuthia"),
            ("sam_ochieng", "Samuel", "Ochieng"),
            ("grace_wan", "Grace", "Wanjiku")
        ]
        instructors = []
        for username, fname, lname in instructors_data:
            user, created = User.objects.get_or_create(username=username, defaults={
                'email': f"{username}@dawanks.com", 'first_name': fname, 'last_name': lname,
                'is_instructor': True, 'is_staff': True
            })
            if created:
                user.set_password("pass123")
                user.save()
            instructors.append(user)

        # Students
        students = []
        for i in range(1, 11):
            user, created = User.objects.get_or_create(username=f"student{i}", defaults={
                'email': f"student{i}@gmail.com", 'first_name': f"Student", 'last_name': str(i),
                'is_student': True
            })
            if created:
                user.set_password("pass123")
                user.save()
            students.append(user)


        # --- 2. CREATE COURSES ---
        self.stdout.write("Creating Automotive Courses & Curriculum...")
        
        course_data = [
            {
                "title": "Mastering Engine Diagnostics & OBD2",
                "description": "A comprehensive guide to understanding engine management systems, reading live data, and diagnosing complex engine misfires using modern OBD2 scanners.",
                "difficulty": "intermediate",
                "price": 15000.00,
                "instructor": instructors[0]
            },
            {
                "title": "Hybrid & EV Electrical Systems",
                "description": "Learn the safety protocols, battery management systems, and inverter diagnostics required to service modern Hybrid and Electric Vehicles safely.",
                "difficulty": "advanced",
                "price": 25000.00,
                "instructor": instructors[1]
            },
            {
                "title": "Automatic Transmission Rebuilds",
                "description": "Step-by-step tear down, inspection, and rebuild of modern CVT and DSG automatic transmissions. Perfect for ambitious mechanics.",
                "difficulty": "advanced",
                "price": 18000.00,
                "instructor": instructors[2]
            },
            {
                "title": "Automotive Basics: Oil, Brakes & Suspension",
                "description": "The perfect starting point for complete beginners. Learn how to perform standard dealership-level maintenance on any standard vehicle.",
                "difficulty": "beginner",
                "price": 8000.00,
                "instructor": instructors[0]
            }
        ]

        courses = []
        for data in course_data:
            course, created = Course.objects.get_or_create(
                title=data["title"], 
                defaults={
                    'description': data["description"],
                    'short_description': data["description"][:50] + "...",
                    'owner': data["instructor"],
                    'price': data["price"],
                    'difficulty': data["difficulty"],
                    'status': 'published',
                    'is_published': True,
                    'is_enrollment_open': True,
                    'is_featured': True if data["difficulty"] == "advanced" else False
                }
            )
            courses.append(course)

            # Generate Modules and Lessons for each course
            if created:
                for mod_num in range(1, 4):
                    module = Module.objects.create(
                        course=course,
                        title=f"Module {mod_num}: Fundamentals",
                        description=f"Core concepts for {course.title} part {mod_num}",
                        order=mod_num
                    )
                    
                    for les_num in range(1, 4):
                        Lesson.objects.create(
                            module=module,
                            title=f"Lesson {mod_num}.{les_num}: Practical Application",
                            content=f"Welcome to this lesson on {course.title}. Here we will cover the practical application of module {mod_num}.",
                            video_url="https://www.youtube.com/embed/dQw4w9WgXcQ" if les_num == 1 else "",
                            order=les_num,
                            is_preview=True if mod_num == 1 and les_num == 1 else False
                        )


        # --- 3. CREATE ENROLLMENTS & PROGRESS ---
        self.stdout.write("Generating Enrollments & Learning Progress...")
        
        for student in students:
            # Enroll each student in 1 to 3 random courses
            enrolled_courses = random.sample(courses, random.randint(1, 3))
            
            for course in enrolled_courses:
                enrollment, created = Enrollment.objects.get_or_create(
                    student=student,
                    course=course,
                    defaults={
                        'status': random.choice(['active', 'active', 'completed']),
                        'enrolled_date': timezone.now() - timedelta(days=random.randint(5, 60))
                    }
                )

                if created:
                    # Generate Financials for this enrollment
                    fee = Fee.objects.create(
                        student=student,
                        course=course,
                        total_fee=course.price,
                        paid=0.00
                    )
                    
                    # Create some payments (Full or Partial)
                    payment_amount = course.price if enrollment.status == 'completed' else (course.price / 2)
                    
                    # FIX: changed method to payment_method
                    Payment.objects.create(
                        fee=fee,
                        amount=payment_amount,
                        payment_method='mpesa',
                        transaction_id=f"MPESA{random.randint(100000, 999999)}",
                        status='completed',
                        payment_date=enrollment.enrolled_date + timedelta(days=1)
                    )
                    
                    # Generate Progress
                    lessons = Lesson.objects.filter(module__course=course)
                    
                    if enrollment.status == 'completed':
                        enrollment.progress_percentage = 100.00
                        enrollment.completed_date = timezone.now() - timedelta(days=random.randint(1, 4))
                        for lesson in lessons:
                            LessonProgress.objects.create(enrollment=enrollment, lesson=lesson, is_completed=True)
                    else:
                        # Partial progress
                        progress = random.randint(10, 80)
                        enrollment.progress_percentage = progress
                        lessons_to_complete = int(len(lessons) * (progress / 100))
                        
                        for i, lesson in enumerate(lessons):
                            if i < lessons_to_complete:
                                LessonProgress.objects.create(enrollment=enrollment, lesson=lesson, is_completed=True)
                                
                    enrollment.save()

        self.stdout.write(self.style.SUCCESS("✅ Database successfully seeded! Your dashboards are now populated."))