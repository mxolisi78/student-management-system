from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from students.models import Student, Subject, Mark

class StudentManagementSystemTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='admin', password='password123')
        self.student = Student.objects.create(
            student_number='SMS001',
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            course='Computer Science'
        )
        self.subject = Subject.objects.create(
            subject_name='Mathematics',
            subject_code='MATH101',
            description='Basic math'
        )

    def test_student_detail_view(self):
        self.client.login(username='admin', password='password123')
        url = reverse('students:student_detail', args=[self.student.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_mark_add_view(self):
        self.client.login(username='admin', password='password123')
        url = reverse('students:mark_add')
        response = self.client.get(url + f'?student={self.student.pk}')
        self.assertEqual(response.status_code, 200)

    def test_download_pdf_report_view(self):
        self.client.login(username='admin', password='password123')
        url = reverse('students:pdf_report', args=[self.student.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)


