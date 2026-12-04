from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Department, Teacher
from .serializers import CourseSerializer, DepartmentSerializer, TeacherSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by('id')
    serializer_class = DepartmentSerializer

    @action(detail=True, methods=['get'])
    def teachers(self, request, pk=None):
        department = self.get_object()
        serializer = TeacherSerializer(department.teachers.all(), many=True)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': 'Cannot delete a department that has related teachers or courses.'},
                status=status.HTTP_409_CONFLICT,
            )


class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.select_related('department').order_by('id')
    serializer_class = TeacherSerializer

    @action(detail=True, methods=['get'])
    def courses(self, request, pk=None):
        teacher = self.get_object()
        serializer = CourseSerializer(teacher.courses.all(), many=True)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {'detail': 'Cannot delete a teacher who has related courses.'},
                status=status.HTTP_409_CONFLICT,
            )
