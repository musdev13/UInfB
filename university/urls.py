from rest_framework.routers import DefaultRouter

from .views import DepartmentViewSet, TeacherViewSet

router = DefaultRouter()
router.register('departments', DepartmentViewSet, basename='department')
router.register('teachers', TeacherViewSet, basename='teacher')

urlpatterns = router.urls
