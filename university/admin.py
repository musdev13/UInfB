from django.contrib import admin
from .models import Course, Department, Enrollment, Student, Teacher


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'enrollment_date')
    search_fields = ('first_name', 'last_name', 'email')


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'specialization', 'experience', 'department')
    list_filter = ('department',)
    search_fields = ('first_name', 'last_name', 'email', 'specialization')


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'building')
    search_fields = ('name', 'building')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'credits', 'teacher', 'department')
    list_filter = ('department',)
    search_fields = ('name', 'teacher__first_name', 'teacher__last_name', 'department__name')


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrollment_date', 'grade', 'status')
    list_filter = ('status', 'enrollment_date')
    search_fields = ('student__first_name', 'student__last_name', 'course__name')
