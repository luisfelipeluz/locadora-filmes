from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import FilmeViewSet, GeneroViewSet, resumo


router = DefaultRouter()
router.register('filmes', FilmeViewSet)
router.register('generos', GeneroViewSet)

# resumo vem antes para não cair em filmes/<id>/
urlpatterns = [
    path('filmes/resumo/', resumo),
] + router.urls
