from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Course, Department, Enrollment, Student, Teacher


class UniversityApiTests(APITestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name='Computer Science',
            building='North Hall',
        )
        self.other_department = Department.objects.create(
            name='History',
            building='South Hall',
        )
        self.teacher = Teacher.objects.create(
            first_name='Ada',
            last_name='Lovelace',
            email='ada@example.com',
            specialization='Programming',
            experience=10,
            department=self.department,
        )
        self.other_teacher = Teacher.objects.create(
            first_name='Alan',
            last_name='Turing',
            email='alan@example.com',
            specialization='History',
            experience=12,
            department=self.other_department,
        )
        self.student = Student.objects.create(
            first_name='Grace',
            last_name='Hopper',
            email='grace@example.com',
            date_of_birth='1980-12-09',
        )
        self.other_student = Student.objects.create(
            first_name='Katherine',
            last_name='Johnson',
            email='katherine@example.com',
            date_of_birth='1981-08-26',
        )
        self.course = Course.objects.create(
            name='Python Foundations',
            description='Introductory programming',
            credits=3,
            teacher=self.teacher,
            department=self.department,
        )
        self.other_course = Course.objects.create(
            name='Modern History',
            description='History course',
            credits=4,
            teacher=self.other_teacher,
            department=self.other_department,
        )

    def test_api_root_lists_resources_and_documentation(self):
        response = self.client.get(reverse('api-root'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            set(response.data),
            {
                'departments',
                'teachers',
                'students',
                'courses',
                'enrollments',
                'docs',
                'schema',
            },
        )
        self.assertTrue(response.data['departments'].endswith(reverse('department-list')))
        self.assertTrue(response.data['docs'].endswith(reverse('swagger-ui')))
        self.assertTrue(response.data['schema'].endswith(reverse('schema')))

    def test_department_crud_and_paginated_list(self):
        list_url = reverse('department-list')
        create_data = {
            'name': 'Mathematics',
            'description': 'Pure and applied mathematics',
            'building': 'East Hall',
        }

        response = self.client.post(list_url, create_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        department_id = response.data['id']

        response = self.client.get(list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
        self.assertIn(department_id, [item['id'] for item in response.data['results']])

        detail_url = reverse('department-detail', args=[department_id])
        self.assertEqual(self.client.get(detail_url).data['name'], 'Mathematics')
        not_found = self.client.get(reverse('department-detail', args=[999999]))
        self.assertEqual(not_found.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(not_found.data['error']['code'], 'not_found')

        update_data = {
            'name': 'Applied Mathematics',
            'description': 'Applied mathematics',
            'building': 'West Hall',
        }
        response = self.client.put(detail_url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.client.patch(detail_url, {'building': 'Central Hall'}, format='json')
        self.assertEqual(response.data['building'], 'Central Hall')

        self.assertEqual(self.client.delete(detail_url).status_code, status.HTTP_204_NO_CONTENT)

    def test_teacher_crud_department_relation_and_courses_action(self):
        list_url = reverse('teacher-list')
        teacher_data = {
            'first_name': 'Katherine',
            'last_name': 'Johnson',
            'email': 'kj@example.com',
            'specialization': 'Mathematics',
            'experience': 8,
            'department_id': self.department.pk,
        }

        response = self.client.post(list_url, teacher_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        teacher_id = response.data['id']
        self.assertEqual(response.data['department_id'], self.department.pk)

        self.assertIn(
            teacher_id,
            [item['id'] for item in self.client.get(list_url).data['results']],
        )
        detail_url = reverse('teacher-detail', args=[teacher_id])
        self.assertEqual(self.client.get(detail_url).data['email'], 'kj@example.com')

        response = self.client.patch(
            detail_url,
            {'specialization': 'Applied mathematics'},
            format='json',
        )
        self.assertEqual(response.data['specialization'], 'Applied mathematics')

        department_teachers = self.client.get(
            reverse('department-teachers', args=[self.department.pk])
        )
        self.assertIn(
            self.teacher.pk,
            [item['id'] for item in department_teachers.data['results']],
        )

        teacher_courses = self.client.get(
            reverse('teacher-courses', args=[self.teacher.pk])
        )
        self.assertEqual(
            [item['id'] for item in teacher_courses.data['results']],
            [self.course.pk],
        )
        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_student_crud_unique_email_and_courses_action(self):
        list_url = reverse('student-list')
        student_data = {
            'first_name': 'Dorothy',
            'last_name': 'Vaughan',
            'email': 'dorothy@example.com',
            'date_of_birth': '1920-09-20',
        }

        response = self.client.post(list_url, student_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        student_id = response.data['id']
        detail_url = reverse('student-detail', args=[student_id])

        self.assertIn(
            student_id,
            [item['id'] for item in self.client.get(list_url).data['results']],
        )
        self.assertEqual(self.client.get(detail_url).data['email'], student_data['email'])

        response = self.client.put(
            detail_url,
            {**student_data, 'last_name': 'Johnson'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response = self.client.patch(detail_url, {'first_name': 'D.'}, format='json')
        self.assertEqual(response.data['first_name'], 'D.')

        duplicate = self.client.post(
            list_url,
            {**student_data, 'first_name': 'Duplicate'},
            format='json',
        )
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(duplicate.data['error']['code'], 'validation_error')

        Enrollment.objects.create(
            student=self.student,
            course=self.course,
            grade='92.50',
            status=Enrollment.Status.COMPLETED,
        )
        courses = self.client.get(reverse('student-courses', args=[self.student.pk]))
        enrollment = courses.data['results'][0]
        self.assertEqual(enrollment['course']['id'], self.course.pk)
        self.assertEqual(enrollment['grade'], '92.50')
        self.assertEqual(enrollment['status'], Enrollment.Status.COMPLETED)

        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_course_crud_foreign_keys_filtering_search_and_students_action(self):
        list_url = reverse('course-list')
        course_data = {
            'name': 'Data Science',
            'description': 'Working with data',
            'credits': 5,
            'teacher_id': self.teacher.pk,
            'department_id': self.department.pk,
        }

        response = self.client.post(list_url, course_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        course_id = response.data['id']
        self.assertEqual(response.data['teacher_id'], self.teacher.pk)
        self.assertEqual(response.data['department_id'], self.department.pk)

        detail_url = reverse('course-detail', args=[course_id])
        self.assertEqual(self.client.get(detail_url).data['name'], course_data['name'])
        response = self.client.patch(detail_url, {'credits': 6}, format='json')
        self.assertEqual(response.data['credits'], 6)

        department_courses = self.client.get(
            list_url,
            {'department': self.department.pk},
        )
        self.assertEqual(
            {item['id'] for item in department_courses.data['results']},
            {self.course.pk, course_id},
        )
        search_results = self.client.get(list_url, {'search': 'Python'})
        self.assertEqual(
            [item['id'] for item in search_results.data['results']],
            [self.course.pk],
        )

        invalid_foreign_key = self.client.post(
            list_url,
            {**course_data, 'teacher_id': 999999},
            format='json',
        )
        self.assertEqual(invalid_foreign_key.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(invalid_foreign_key.data['error']['code'], 'validation_error')

        Enrollment.objects.create(
            student=self.student,
            course=self.course,
            grade='80.00',
            status=Enrollment.Status.COMPLETED,
        )
        students = self.client.get(reverse('course-students', args=[self.course.pk]))
        enrollment = students.data['results'][0]
        self.assertEqual(enrollment['student']['id'], self.student.pk)
        self.assertEqual(enrollment['grade'], '80.00')
        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_enrollment_rules_and_crud(self):
        list_url = reverse('enrollment-list')
        enrollment_data = {
            'student_id': self.student.pk,
            'course_id': self.course.pk,
        }

        response = self.client.post(list_url, enrollment_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        enrollment_id = response.data['id']
        detail_url = reverse('enrollment-detail', args=[enrollment_id])
        self.assertEqual(response.data['status'], Enrollment.Status.IN_PROGRESS)
        self.assertIsNone(response.data['grade'])

        self.assertIn(
            enrollment_id,
            [item['id'] for item in self.client.get(list_url).data['results']],
        )
        self.assertEqual(self.client.get(detail_url).data['id'], enrollment_id)

        invalid_student = self.client.post(
            list_url,
            {**enrollment_data, 'student_id': 999999},
            format='json',
        )
        self.assertEqual(invalid_student.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(invalid_student.data['error']['code'], 'validation_error')

        invalid_course = self.client.post(
            list_url,
            {**enrollment_data, 'course_id': 999999},
            format='json',
        )
        self.assertEqual(invalid_course.status_code, status.HTTP_400_BAD_REQUEST)

        duplicate = self.client.post(list_url, enrollment_data, format='json')
        self.assertEqual(duplicate.status_code, status.HTTP_400_BAD_REQUEST)

        grade_in_progress = self.client.patch(
            detail_url,
            {'grade': '75.00'},
            format='json',
        )
        self.assertEqual(grade_in_progress.status_code, status.HTTP_400_BAD_REQUEST)

        invalid_grade = self.client.patch(
            detail_url,
            {'status': Enrollment.Status.COMPLETED, 'grade': '100.01'},
            format='json',
        )
        self.assertEqual(invalid_grade.status_code, status.HTTP_400_BAD_REQUEST)

        invalid_status = self.client.patch(
            detail_url,
            {'status': 'paused'},
            format='json',
        )
        self.assertEqual(invalid_status.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.patch(
            detail_url,
            {'status': Enrollment.Status.COMPLETED, 'grade': '87.50'},
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['grade'], '87.50')
        self.assertEqual(response.data['status'], Enrollment.Status.COMPLETED)

        self.assertEqual(
            self.client.delete(detail_url).status_code,
            status.HTTP_204_NO_CONTENT,
        )

    def test_delete_is_protected_for_related_objects_and_errors_are_uniform(self):
        Enrollment.objects.create(
            student=self.student,
            course=self.course,
            grade='80.00',
            status=Enrollment.Status.COMPLETED,
        )
        detail_urls = (
            reverse('department-detail', args=[self.department.pk]),
            reverse('teacher-detail', args=[self.teacher.pk]),
            reverse('student-detail', args=[self.student.pk]),
            reverse('course-detail', args=[self.course.pk]),
        )

        for url in detail_urls:
            with self.subTest(url=url):
                response = self.client.delete(url)
                self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
                self.assertEqual(response.data['error']['code'], 'conflict')
                self.assertIn('details', response.data['error'])

    def test_openapi_and_swagger_pages_are_available(self):
        schema_response = self.client.get(reverse('schema'))
        self.assertEqual(schema_response.status_code, status.HTTP_200_OK)

        docs_response = self.client.get(reverse('swagger-ui'))
        self.assertEqual(docs_response.status_code, status.HTTP_200_OK)
