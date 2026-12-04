from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Student(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    date_of_birth = models.DateField()
    enrollment_date = models.DateField(default=timezone.localdate)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Department(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    building = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Teacher(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    specialization = models.CharField(max_length=100)
    experience = models.PositiveIntegerField()
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='teachers',
    )

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Course(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    credits = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.PROTECT,
        related_name='courses',
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name='courses',
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(credits__gt=0),
                name='course_credits_positive',
            ),
        ]

    def __str__(self):
        return self.name


class Enrollment(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name='enrollments',
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='enrollments',
    )
    enrollment_date = models.DateField(default=timezone.localdate)
    grade = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    status = models.CharField(
        max_length=11,
        choices=Status.choices,
        default=Status.IN_PROGRESS,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'course'],
                name='unique_student_course_enrollment',
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=['in_progress', 'completed', 'failed'],
                ),
                name='enrollment_status_valid',
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(grade__isnull=True)
                    | models.Q(grade__gte=0, grade__lte=100)
                ),
                name='enrollment_grade_0_100',
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(status='in_progress')
                    | models.Q(grade__isnull=True)
                ),
                name='in_progress_grade_null',
            ),
        ]

    def __str__(self):
        return f'{self.student} - {self.course}'
