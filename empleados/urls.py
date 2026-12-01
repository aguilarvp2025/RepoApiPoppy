from django.urls import path
from . import views
 
urlpatterns = [
    path('departamentos/', views.lista_departamentos),
    path('departamentos/<int:id>/', views.detalle_departamento),
    path('puestos/', views.lista_puestos),
    path('puestos/<int:id>/', views.detalle_puesto),
    path('empleados/', views.lista_empleados),
    path('empleados/<int:id>/', views.detalle_empleado),
]
 
