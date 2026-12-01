import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .services import (DepartamentoService, ErrorNegocio, EmpleadoService,
                       PuestoService)


def leer_json(request):
    try:
        datos = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ErrorNegocio("JSON inválido")
    if not isinstance(datos, dict):
        raise ErrorNegocio("Se esperaba un objeto JSON")
    return datos


def no_permitido():
    return JsonResponse({"error": "Método no permitido"}, status=405)


def vista_lista(servicio):
    @csrf_exempt
    def vista(request):
        try:
            if request.method == "GET":
                datos = [servicio.a_dict(o) for o in servicio.listar()]
                return JsonResponse(datos, safe=False)
            if request.method == "POST":
                objeto = servicio.crear(leer_json(request))
                return JsonResponse(servicio.a_dict(objeto), status=201)
            return no_permitido()
        except ErrorNegocio as ex:
            return JsonResponse({"error": ex.mensaje}, status=ex.status)
    return vista


def vista_detalle(servicio):
    @csrf_exempt
    def vista(request, id):
        try:
            if request.method == "GET":
                return JsonResponse(servicio.a_dict(servicio.obtener(id)))
            if request.method == "PUT":
                objeto = servicio.actualizar(id, leer_json(request))
                return JsonResponse(servicio.a_dict(objeto))
            if request.method == "DELETE":
                servicio.eliminar(id)
                return JsonResponse({"mensaje": "Registro eliminado"})
            return no_permitido()
        except ErrorNegocio as ex:
            return JsonResponse({"error": ex.mensaje}, status=ex.status)
    return vista


lista_departamentos = vista_lista(DepartamentoService())
detalle_departamento = vista_detalle(DepartamentoService())
lista_puestos = vista_lista(PuestoService())
detalle_puesto = vista_detalle(PuestoService())
lista_empleados = vista_lista(EmpleadoService())
detalle_empleado = vista_detalle(EmpleadoService())