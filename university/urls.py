from django.urls import path

from .views import (
    ApiRootView,
    CourseDetailView,
    CourseListView,
    CourseStudentListView,
    DepartmentDetailView,
    DepartmentListView,
    DepartmentTeacherListView,
    EnrollmentDetailView,
    EnrollmentListView,
    StudentCourseListView,
    StudentDetailView,
    StudentListView,
    TeacherCourseListView,
    TeacherDetailView,
    TeacherListView,
)

urlpatterns = [
    path('', ApiRootView.as_view(), name='api-root'),
    path('departments/', DepartmentListView.as_view(), name='department-list'),
    path('departments/<int:pk>/', DepartmentDetailView.as_view(), name='department-detail'),
    path(
        'departments/<int:pk>/teachers/',
        DepartmentTeacherListView.as_view(),
        name='department-teachers',
    ),
    path('teachers/', TeacherListView.as_view(), name='teacher-list'),
    path('teachers/<int:pk>/', TeacherDetailView.as_view(), name='teacher-detail'),
    path(
        'teachers/<int:pk>/courses/',
        TeacherCourseListView.as_view(),
        name='teacher-courses',
    ),
    path('students/', StudentListView.as_view(), name='student-list'),
    path('students/<int:pk>/', StudentDetailView.as_view(), name='student-detail'),
    path(
        'students/<int:pk>/courses/',
        StudentCourseListView.as_view(),
        name='student-courses',
    ),
    path('courses/', CourseListView.as_view(), name='course-list'),
    path('courses/<int:pk>/', CourseDetailView.as_view(), name='course-detail'),
    path(
        'courses/<int:pk>/students/',
        CourseStudentListView.as_view(),
        name='course-students',
    ),
    path('enrollments/', EnrollmentListView.as_view(), name='enrollment-list'),
    path(
        'enrollments/<int:pk>/',
        EnrollmentDetailView.as_view(),
        name='enrollment-detail',
    ),
]
