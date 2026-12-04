from rest_framework import serializers

from .models import Department, Teacher


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ('id', 'name', 'description', 'building')
        read_only_fields = ('id',)


class TeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Teacher
        fields = (
            'id',
            'first_name',
            'last_name',
            'email',
            'specialization',
            'experience',
            'department',
        )
        read_only_fields = ('id',)
