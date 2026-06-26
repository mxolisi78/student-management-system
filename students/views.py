import os  # ADD THIS IMPORT
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse  # ADD THIS IMPORT
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Avg, Count, Max, Min, Q
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import get_template
from .models import Student, Subject, Mark
from .forms import StudentForm, SubjectForm, MarkForm
from .utils import generate_student_report
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

# Authentication Views
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('students:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
            return render(request, 'registration/login.html')
    
    return render(request, 'registration/login.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

# Dashboard View
@login_required
def dashboard(request):
    total_students = Student.objects.count()
    total_subjects = Subject.objects.count()
    total_marks = Mark.objects.count()
    
    # Get average marks per subject
    subject_stats = Subject.objects.annotate(
        avg_mark=Avg('marks__mark'),
        student_count=Count('marks__student', distinct=True)
    )
    
    # Recent students
    recent_students = Student.objects.order_by('-created_at')[:5]
    
    # Chart data
    chart_labels = [subject.subject_name for subject in subject_stats]
    chart_data = [float(subject.avg_mark) if subject.avg_mark else 0 for subject in subject_stats]
    
    context = {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_marks': total_marks,
        'subject_stats': subject_stats,
        'recent_students': recent_students,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    }
    return render(request, 'students/dashboard_home.html', context)  # Changed to new template

# Student CRUD Views
@login_required
def student_list(request):
    students = Student.objects.all().order_by('last_name', 'first_name')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(student_number__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    context = {
        'students': students,
        'search_query': search_query,
    }
    return render(request, 'students/student_list.html', context)

@login_required
def student_add(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student {student.full_name} added successfully!')
            return redirect('students:student_list')
    else:
        form = StudentForm()
    
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Add Student'})

@login_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student {student.full_name} updated successfully!')
            return redirect('students:student_list')
    else:
        form = StudentForm(instance=student)
    
    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student'})

@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student_name = student.full_name
        student.delete()
        messages.success(request, f'Student {student_name} deleted successfully!')
        return redirect('students:student_list')
    
    return render(request, 'students/student_confirm_delete.html', {'student': student})

@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    marks = student.marks.all().select_related('subject')
    
    # Calculate statistics
    total_marks = marks.count()
    average_mark = marks.aggregate(Avg('mark'))['mark__avg']
    highest_mark = marks.aggregate(Max('mark'))['mark__max']
    lowest_mark = marks.aggregate(Min('mark'))['mark__min']
    
    context = {
        'student': student,
        'marks': marks,
        'total_marks': total_marks,
        'average_mark': average_mark,
        'highest_mark': highest_mark,
        'lowest_mark': lowest_mark,
    }
    return render(request, 'students/student_detail.html', context)

# Subject CRUD Views
@login_required
def subject_list(request):
    subjects = Subject.objects.all().order_by('subject_code')
    return render(request, 'students/subject_list.html', {'subjects': subjects})

@login_required
def subject_add(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f'Subject {subject.subject_name} added successfully!')
            return redirect('students:subject_list')
    else:
        form = SubjectForm()
    
    return render(request, 'students/subject_form.html', {'form': form, 'title': 'Add Subject'})

@login_required
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f'Subject {subject.subject_name} updated successfully!')
            return redirect('students:subject_list')
    else:
        form = SubjectForm(instance=subject)
    
    return render(request, 'students/subject_form.html', {'form': form, 'title': 'Edit Subject'})

@login_required
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject_name = subject.subject_name
        subject.delete()
        messages.success(request, f'Subject {subject_name} deleted successfully!')
        return redirect('students:subject_list')
    
    return render(request, 'students/subject_confirm_delete.html', {'subject': subject})

# Mark Management Views - SINGLE DEFINITION
@login_required
def mark_add(request):
    if request.method == 'POST':
        form = MarkForm(request.POST)
        if form.is_valid():
            mark = form.save()
            messages.success(request, f'Mark added successfully for {mark.student.full_name}')
            return redirect('students:student_detail', pk=mark.student.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        # Pre-fill student if passed in URL
        student_id = request.GET.get('student')
        initial = {}
        if student_id:
            try:
                student = Student.objects.get(pk=student_id)
                initial['student'] = student
            except Student.DoesNotExist:
                pass
        form = MarkForm(initial=initial)
    
    return render(request, 'students/mark_form.html', {'form': form, 'title': 'Add Mark'})

@login_required
def mark_edit(request, pk):
    mark = get_object_or_404(Mark, pk=pk)
    if request.method == 'POST':
        form = MarkForm(request.POST, instance=mark)
        if form.is_valid():
            mark = form.save()
            messages.success(request, f'Mark updated successfully for {mark.student.full_name}')
            return redirect('students:student_detail', pk=mark.student.pk)
    else:
        form = MarkForm(instance=mark)
    
    return render(request, 'students/mark_form.html', {'form': form, 'title': 'Edit Mark'})

@login_required
def mark_delete(request, pk):
    mark = get_object_or_404(Mark, pk=pk)
    student_pk = mark.student.pk
    if request.method == 'POST':
        mark.delete()
        messages.success(request, 'Mark deleted successfully!')
        return redirect('students:student_detail', pk=student_pk)
    
    return render(request, 'students/mark_confirm_delete.html', {'mark': mark})

# Report Views
@login_required
def reports(request):
    """Display comprehensive student performance reports"""
    # Get all students with their average marks and subject counts
    students = Student.objects.annotate(
        avg_mark=Avg('marks__mark'),
        total_subjects=Count('marks', distinct=True),
        total_marks=Count('marks')
    ).order_by('-avg_mark')
    
    # Calculate overall statistics
    total_students = students.count()
    total_with_marks = students.filter(avg_mark__isnull=False).count()
    total_without_marks = total_students - total_with_marks
    
    # Get subject statistics
    subject_stats = Subject.objects.annotate(
        avg_mark=Avg('marks__mark'),
        student_count=Count('marks__student', distinct=True),
        highest_mark=Max('marks__mark'),
        lowest_mark=Min('marks__mark')
    )
    
    # Calculate pass/fail statistics
    passing_students = 0
    failing_students = 0
    for student in students:
        if student.avg_mark and student.avg_mark >= 50:
            passing_students += 1
        elif student.avg_mark:
            failing_students += 1
    
    # Course distribution
    course_stats = Student.objects.values('course').annotate(
        count=Count('id'),
        avg_mark=Avg('marks__mark')
    )
    
    # Overall average
    overall_avg = students.aggregate(Avg('avg_mark'))['avg_mark__avg']
    
    context = {
        'students': students,
        'total_students': total_students,
        'total_with_marks': total_with_marks,
        'total_without_marks': total_without_marks,
        'passing_students': passing_students,
        'failing_students': failing_students,
        'overall_avg': overall_avg,
        'subject_stats': subject_stats,
        'course_stats': course_stats,
    }
    return render(request, 'students/reports.html', context)

@login_required
def top_performers(request):
    """Display top performing students"""
    # Get top 10 students with marks
    top_students = Student.objects.annotate(
        avg_mark=Avg('marks__mark'),
        total_marks=Count('marks')
    ).filter(
        avg_mark__isnull=False
    ).order_by('-avg_mark')[:10]
    
    # Get student with highest single mark
    highest_mark = Mark.objects.order_by('-mark').first()
    
    # Calculate average of top performers
    avg_top_performers = 0
    if top_students:
        total_avg = sum([s.avg_mark for s in top_students if s.avg_mark])
        avg_top_performers = total_avg / len(top_students) if top_students else 0
    
    context = {
        'top_students': top_students,
        'highest_mark': highest_mark,
        'avg_top_performers': avg_top_performers,
        'total_top_students': len(top_students),
    }
    return render(request, 'students/top_performers.html', context)

@login_required
def student_marks(request, student_id):
    """View all marks for a specific student"""
    student = get_object_or_404(Student, pk=student_id)
    marks = student.marks.all().select_related('subject')
    
    # Calculate statistics
    total_marks = marks.count()
    average_mark = marks.aggregate(Avg('mark'))['mark__avg']
    highest_mark = marks.aggregate(Max('mark'))['mark__max']
    lowest_mark = marks.aggregate(Min('mark'))['mark__min']
    
    context = {
        'student': student,
        'marks': marks,
        'total_marks': total_marks,
        'average_mark': average_mark,
        'highest_mark': highest_mark,
        'lowest_mark': lowest_mark,
    }
    return render(request, 'students/student_marks.html', context)
# Additional Features
@login_required
def export_excel(request):
    """Export all student data to Excel"""
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=students_report.xlsx'
    
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Students Report"
    
    # Headers
    headers = ['Student Number', 'Name', 'Email', 'Course', 'Average Mark', 'Status']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="2c3e50", end_color="2c3e50", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")
    
    # Data
    students = Student.objects.annotate(avg_mark=Avg('marks__mark'))
    for row, student in enumerate(students, 2):
        ws.cell(row=row, column=1, value=student.student_number)
        ws.cell(row=row, column=2, value=student.full_name)
        ws.cell(row=row, column=3, value=student.email)
        ws.cell(row=row, column=4, value=student.course)
        ws.cell(row=row, column=5, value=f"{student.avg_mark:.1f}%" if student.avg_mark else "N/A")
        ws.cell(row=row, column=6, value="Pass" if (student.avg_mark and student.avg_mark >= 50) else "Fail" if student.avg_mark else "No Data")
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = (max_length + 2)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    wb.save(response)
    return response

@login_required
def download_pdf_report(request, student_id):
    """Download student performance report as PDF"""
    try:
        return generate_student_report(student_id)
    except Student.DoesNotExist:
        messages.error(request, 'Student not found!')
        return redirect('students:student_list')

@login_required
def send_results_email(request, student_id):
    """Send student results via email"""
    student = get_object_or_404(Student, pk=student_id)
    marks = student.marks.all().select_related('subject')
    
    # Calculate average
    avg_mark = marks.aggregate(Avg('mark'))['mark__avg']
    
    # Build email content
    subject = f"Your Academic Results - {student.full_name}"
    
    message = f"""
Dear {student.full_name},

Here are your academic results:

Student Number: {student.student_number}
Course: {student.course}

Results:
"""
    for mark in marks:
        message += f"\n{mark.subject.subject_name}: {mark.mark}% - {'PASS' if mark.is_passing else 'FAIL'}"
    
    message += f"""

Overall Average: {avg_mark:.1f}% if avg_mark else 'N/A'
Status: {'PASS' if avg_mark and avg_mark >= 50 else 'FAIL' if avg_mark else 'No marks'}

Thank you,
Student Management System
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [student.email],
            fail_silently=False,
        )
        messages.success(request, f'Results sent to {student.email}!')
    except Exception as e:
        messages.error(request, f'Failed to send email: {str(e)}')
    
    return redirect('students:student_detail', pk=student_id)