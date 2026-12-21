from rest_framework.routers import DefaultRouter
from .views import LocacaoViewSet


router = DefaultRouter()
router.register('locacoes', LocacaoViewSet)

urlpatterns = router.urls
