from rest_framework.routers import DefaultRouter

from .views import (
    CourseViewSet,
    DepartmentViewSet,
    EnrollmentViewSet,
    StudentViewSet,
    TeacherViewSet,
)

router = DefaultRouter()
router.register('departments', DepartmentViewSet, basename='department')
router.register('teachers', TeacherViewSet, basename='teacher')
router.register('students', StudentViewSet, basename='student')
router.register('courses', CourseViewSet, basename='course')
router.register('enrollments', EnrollmentViewSet, basename='enrollment')

urlpatterns = router.urls
