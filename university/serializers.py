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


class EnrollmentSerializer(serializers.ModelSerializer):
    student_id = serializers.PrimaryKeyRelatedField(
        source='student',
        queryset=Student.objects.all(),
    )
    course_id = serializers.PrimaryKeyRelatedField(
        source='course',
        queryset=Course.objects.all(),
    )

    class Meta:
        model = Enrollment
        fields = (
            'id',
            'student_id',
            'course_id',
            'enrollment_date',
            'grade',
            'status',
        )
        read_only_fields = ('id',)

    def validate(self, attrs):
        status_value = attrs.get(
            'status',
            self.instance.status if self.instance else Enrollment.Status.IN_PROGRESS,
        )
        grade = attrs.get('grade', self.instance.grade if self.instance else None)
        if status_value == Enrollment.Status.IN_PROGRESS and grade is not None:
            raise serializers.ValidationError(
                {'grade': 'A grade can only be set after the course is finished.'}
            )

        return attrs
