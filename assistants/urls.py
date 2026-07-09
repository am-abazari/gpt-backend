from rest_framework.routers import DefaultRouter

from .views import AssistantViewSet

app_name = 'assistants'

router = DefaultRouter()
router.register('', AssistantViewSet, basename='assistant')

urlpatterns = router.urls
