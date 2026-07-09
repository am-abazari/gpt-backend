from rest_framework.routers import DefaultRouter

from .views import AIModelViewSet

app_name = 'ai_models'

router = DefaultRouter()
router.register('', AIModelViewSet, basename='ai-model')

urlpatterns = router.urls
