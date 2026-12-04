from django.db.models.deletion import ProtectedError
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from .exceptions import ResourceConflict
from .models import Course, Department, Enrollment, Student, Teacher
from .serializers import (
    CourseSerializer,
    CourseStudentEnrollmentSerializer,
    DepartmentSerializer,
    EnrollmentSerializer,
    StudentCourseEnrollmentSerializer,
    StudentSerializer,
    TeacherSerializer,
)


class PaginatedRelatedListMixin:
    def paginated_list(self, queryset, serializer_class):
        page = self.paginate_queryset(queryset)
        serializer = serializer_class(
            page if page is not None else queryset,
            many=True,
            context=self.get_serializer_context(),
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)


class DepartmentViewSet(PaginatedRelatedListMixin, viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by('id')
    serializer_class = DepartmentSerializer

    @extend_schema(responses=TeacherSerializer(many=True))
    @action(detail=True, methods=['get'])
    def teachers(self, request, pk=None):
        department = self.get_object()
        return self.paginated_list(
            department.teachers.order_by('id'),
            TeacherSerializer,
        )

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError as exc:
            raise ResourceConflict(
                'Cannot delete a department that has related teachers or courses.'
            ) from exc


class TeacherViewSet(PaginatedRelatedListMixin, viewsets.ModelViewSet):
    queryset = Teacher.objects.select_related('department').order_by('id')
    serializer_class = TeacherSerializer

    @extend_schema(responses=CourseSerializer(many=True))
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        teacher = self.get_object()
        return self.paginated_list(
            teacher.courses.order_by('id'),
            CourseSerializer,
        )

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError as exc:
            raise ResourceConflict('Cannot delete a teacher who has related courses.') from exc


class StudentViewSet(PaginatedRelatedListMixin, viewsets.ModelViewSet):
    queryset = Student.objects.all().order_by('id')
    serializer_class = StudentSerializer

    @extend_schema(responses=StudentCourseEnrollmentSerializer(many=True))
    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        student = self.get_object()
        enrollments = student.enrollments.select_related(
            'course',
            'course__teacher',
            'course__department',
        )
        return self.paginated_list(
            enrollments.order_by('id'),
            StudentCourseEnrollmentSerializer,
        )

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError as exc:
            raise ResourceConflict('Cannot delete a student who has course enrollments.') from exc


class CourseViewSet(PaginatedRelatedListMixin, viewsets.ModelViewSet):
    queryset = Course.objects.select_related('teacher', 'department').order_by('id')
    serializer_class = CourseSerializer
    filter_backends = (DjangoFilterBackend, SearchFilter)
    filterset_fields = ('department',)
    search_fields = ('name',)

    @extend_schema(responses=CourseStudentEnrollmentSerializer(many=True))
    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        course = self.get_object()
        enrollments = course.enrollments.select_related('student').order_by('id')
        return self.paginated_list(enrollments, CourseStudentEnrollmentSerializer)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError as exc:
            raise ResourceConflict(
                'Cannot delete a course that has student enrollments.'
            ) from exc


class EnrollmentViewSet(PaginatedRelatedListMixin, viewsets.ModelViewSet):
    queryset = Enrollment.objects.select_related(
        'student',
        'course',
        'course__teacher',
        'course__department',
    ).order_by('id')
    serializer_class = EnrollmentSerializer
