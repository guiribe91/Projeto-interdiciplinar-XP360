from django.urls import path
from . import views

urlpatterns = [
    path('concluir/<int:missao_id>/', views.concluir_missao, name="concluir_missao"),
    path("criar-missao/", views.criar_missao, name="criar_missao"),

]
