from rest_framework import serializers

from .models import Course, Department, Enrollment, Student, Teacher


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
    teacher_id = serializers.PrimaryKeyRelatedField(
        source='teacher',
        queryset=Teacher.objects.all(),
    )
    department_id = serializers.PrimaryKeyRelatedField(
        source='department',
        queryset=Department.objects.all(),
    )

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
        read_only_fields = ('id',)


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = (
            'id',
            'first_name',
            'last_name',
            'email',
            'date_of_birth',
            'enrollment_date',
        )
        read_only_fields = ('id',)


class StudentCourseEnrollmentSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ('course', 'enrollment_date', 'grade', 'status')
        read_only_fields = fields


class CourseStudentEnrollmentSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)

    class Meta:
        model = Enrollment
        fields = ('student', 'enrollment_date', 'grade', 'status')
        read_only_fields = fields
