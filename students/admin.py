from django.contrib import admin
from .models import Student, Subject, Mark

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_number', 'full_name', 'email', 'course']
    search_fields = ['student_number', 'first_name', 'last_name', 'email']
    list_filter = ['course']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['subject_code', 'subject_name']
    search_fields = ['subject_code', 'subject_name']

@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'mark', 'is_passing']
    list_filter = ['subject', 'student__course']
    search_fields = ['student__first_name', 'student__last_name', 'subject__subject_name']