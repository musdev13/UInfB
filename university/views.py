from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import APIException, MethodNotAllowed, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.reverse import reverse
from rest_framework.response import Response
from rest_framework.views import APIView, exception_handler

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


class ResourceConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'The requested operation conflicts with related resources.'
    default_code = 'conflict'


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    details = response.data
    if isinstance(details, dict) and len(details) == 1 and 'detail' in details:
        details = details['detail']

    response_detail = (
        response.data.get('detail')
        if isinstance(response.data, dict)
        else response.data
    )
    code = (
        'validation_error'
        if isinstance(exc, ValidationError)
        else getattr(exc, 'default_code', None)
        or getattr(response_detail, 'code', 'error')
    )
    response.data = {
        'error': {
            'code': code,
            'details': details,
        },
    }
    return response


class ApiRootView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(
            {
                'departments': reverse('department-list', request=request),
                'teachers': reverse('teacher-list', request=request),
                'students': reverse('student-list', request=request),
                'courses': reverse('course-list', request=request),
                'enrollments': reverse('enrollment-list', request=request),
                'docs': reverse('swagger-ui', request=request),
                'schema': reverse('schema', request=request),
            }
        )


class PaginatedListMixin:
    def paginated_response(self, request, queryset, serializer_class):
        paginator = PageNumberPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = serializer_class(
            page if page is not None else queryset,
            many=True,
            context={'request': request, 'view': self},
        )
        if page is not None:
            return paginator.get_paginated_response(serializer.data)
        return Response(serializer.data)


class DepartmentListView(PaginatedListMixin, APIView):
    def get(self, request):
        return self.paginated_response(
            request,
            Department.objects.all().order_by('id'),
            DepartmentSerializer,
        )

    def post(self, request):
        serializer = DepartmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class DepartmentDetailView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Department, pk=pk)

    def get(self, request, pk):
        department = self.get_object(pk)
        return Response(DepartmentSerializer(department).data)

    def put(self, request, pk):
        department = self.get_object(pk)
        serializer = DepartmentSerializer(department, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        department = self.get_object(pk)
        serializer = DepartmentSerializer(department, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        department = self.get_object(pk)
        try:
            department.delete()
        except ProtectedError as exc:
            raise ResourceConflict(
                'Cannot delete a department that has related teachers or courses.'
            ) from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class DepartmentTeacherListView(PaginatedListMixin, APIView):
    @extend_schema(responses=TeacherSerializer(many=True))
    def get(self, request, pk):
        department = get_object_or_404(Department, pk=pk)
        return self.paginated_response(
            request,
            department.teachers.select_related('department').order_by('id'),
            TeacherSerializer,
        )


class TeacherListView(PaginatedListMixin, APIView):
    def get(self, request):
        return self.paginated_response(
            request,
            Teacher.objects.select_related('department').order_by('id'),
            TeacherSerializer,
        )

    def post(self, request):
        serializer = TeacherSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class TeacherDetailView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Teacher.objects.select_related('department'), pk=pk)

    def get(self, request, pk):
        return Response(TeacherSerializer(self.get_object(pk)).data)

    def put(self, request, pk):
        teacher = self.get_object(pk)
        serializer = TeacherSerializer(teacher, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        teacher = self.get_object(pk)
        serializer = TeacherSerializer(teacher, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        teacher = self.get_object(pk)
        try:
            teacher.delete()
        except ProtectedError as exc:
            raise ResourceConflict('Cannot delete a teacher who has related courses.') from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class TeacherCourseListView(PaginatedListMixin, APIView):
    @extend_schema(responses=CourseSerializer(many=True))
    def get(self, request, pk):
        teacher = get_object_or_404(Teacher, pk=pk)
        return self.paginated_response(
            request,
            teacher.courses.select_related('teacher', 'department').order_by('id'),
            CourseSerializer,
        )


class StudentListView(PaginatedListMixin, APIView):
    def get(self, request):
        return self.paginated_response(
            request,
            Student.objects.all().order_by('id'),
            StudentSerializer,
        )

    def post(self, request):
        serializer = StudentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class StudentDetailView(APIView):
    def get_object(self, pk):
        return get_object_or_404(Student, pk=pk)

    def get(self, request, pk):
        return Response(StudentSerializer(self.get_object(pk)).data)

    def put(self, request, pk):
        student = self.get_object(pk)
        serializer = StudentSerializer(student, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        student = self.get_object(pk)
        serializer = StudentSerializer(student, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        student = self.get_object(pk)
        try:
            student.delete()
        except ProtectedError as exc:
            raise ResourceConflict('Cannot delete a student who has course enrollments.') from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class StudentCourseListView(PaginatedListMixin, APIView):
    @extend_schema(responses=StudentCourseEnrollmentSerializer(many=True))
    def get(self, request, pk):
        student = get_object_or_404(Student, pk=pk)
        return self.paginated_response(
            request,
            student.enrollments.select_related(
                'course',
                'course__teacher',
                'course__department',
            ).order_by('id'),
            StudentCourseEnrollmentSerializer,
        )


class CourseListView(PaginatedListMixin, APIView):
    def get(self, request):
        queryset = Course.objects.select_related('teacher', 'department').order_by('id')
        department_id = request.query_params.get('department')
        if department_id:
            queryset = queryset.filter(department_id=department_id)
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)
        return self.paginated_response(request, queryset, CourseSerializer)

    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class CourseDetailView(APIView):
    def get_object(self, pk):
        return get_object_or_404(
            Course.objects.select_related('teacher', 'department'),
            pk=pk,
        )

    def get(self, request, pk):
        return Response(CourseSerializer(self.get_object(pk)).data)

    def put(self, request, pk):
        course = self.get_object(pk)
        serializer = CourseSerializer(course, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        course = self.get_object(pk)
        serializer = CourseSerializer(course, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        course = self.get_object(pk)
        try:
            course.delete()
        except ProtectedError as exc:
            raise ResourceConflict('Cannot delete a course that has student enrollments.') from exc
        return Response(status=status.HTTP_204_NO_CONTENT)


class CourseStudentListView(PaginatedListMixin, APIView):
    @extend_schema(responses=CourseStudentEnrollmentSerializer(many=True))
    def get(self, request, pk):
        course = get_object_or_404(Course, pk=pk)
        return self.paginated_response(
            request,
            course.enrollments.select_related('student').order_by('id'),
            CourseStudentEnrollmentSerializer,
        )


class EnrollmentListView(PaginatedListMixin, APIView):
    def get(self, request):
        queryset = Enrollment.objects.select_related(
            'student',
            'course',
            'course__teacher',
            'course__department',
        ).order_by('id')
        return self.paginated_response(request, queryset, EnrollmentSerializer)

    def post(self, request):
        serializer = EnrollmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class EnrollmentDetailView(APIView):
    def get_object(self, pk):
        return get_object_or_404(
            Enrollment.objects.select_related(
                'student',
                'course',
                'course__teacher',
                'course__department',
            ),
            pk=pk,
        )

    def get(self, request, pk):
        return Response(EnrollmentSerializer(self.get_object(pk)).data)

    def put(self, request, pk):
        raise MethodNotAllowed('PUT')

    def patch(self, request, pk):
        enrollment = self.get_object(pk)
        serializer = EnrollmentSerializer(enrollment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        enrollment = self.get_object(pk)
        enrollment.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
