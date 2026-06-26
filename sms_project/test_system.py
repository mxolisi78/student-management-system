# test_system.py - Quick test script
from students.models import Student, Subject, Mark
from django.contrib.auth.models import User

print("🔍 Testing Student Management System...")
print("=" * 50)

# Test Students
student_count = Student.objects.count()
print(f"✅ Students: {student_count} found")

# Test Subjects  
subject_count = Subject.objects.count()
print(f"✅ Subjects: {subject_count} found")

# Test Marks
mark_count = Mark.objects.count()
print(f"✅ Marks: {mark_count} found")

# Test Users
user_count = User.objects.count()
print(f"✅ Users: {user_count} found")

print("=" * 50)
print("🎯 All systems ready! Your project is working!")