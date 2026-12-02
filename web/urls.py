from django.urls import path

from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('<str:entidad>/', views.lista, name='lista'),
    path('<str:entidad>/nuevo/', views.formulario, name='nuevo'),
    path('<str:entidad>/<int:id>/editar/', views.formulario, name='editar'),
    path('<str:entidad>/<int:id>/eliminar/', views.eliminar, name='eliminar'),
]
