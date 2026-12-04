from rest_framework import serializers

from .models import Course, Department, Teacher


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ('id', 'name', 'description', 'building')
        read_only_fields = ('id',)


class TeacherSerializer(serializers.ModelSerializer):
    department_id = serializers.PrimaryKeyRelatedField(
        source='department',
        queryset=Department.objects.all(),
    )

    class Meta:
        model = Teacher
        fields = (
            'id',
            'first_name',
            'last_name',
            'email',
            'specialization',
            'experience',
            'department_id',
        )
        read_only_fields = ('id',)


class CourseSerializer(serializers.ModelSerializer):
    teacher_id = serializers.PrimaryKeyRelatedField(source='teacher', read_only=True)
    department_id = serializers.PrimaryKeyRelatedField(source='department', read_only=True)

    class Meta:
        model = Course
        fields = (
            'id',
            'name',
            'description',
            'credits',
            'teacher_id',
            'department_id',
        )
        read_only_fields = fields
