from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.forms.models import model_to_dict

from .models import Departamento, Empleado, Puesto


class ErrorNegocio(Exception):
    def __init__(self, mensaje, status=400):
        self.mensaje, self.status = mensaje, status


class Servicio:
    def listar(self):
        return self.modelo.objects.all()

    def obtener(self, id):
        objeto = self.modelo.objects.filter(id=id).first()
        if not objeto:
            raise ErrorNegocio("Registro no encontrado", 404)
        return objeto

    def crear(self, datos):
        return self.guardar(self.modelo(), datos)

    def actualizar(self, id, datos):
        return self.guardar(self.obtener(id), datos)

    def eliminar(self, id):
        try:
            self.obtener(id).delete()
        except ProtectedError:
            raise ErrorNegocio("No se puede eliminar porque está en uso", 409)

    def guardar(self, objeto, datos):
        for campo in self.campos:
            setattr(objeto, campo, datos.get(campo) or "")
        try:
            objeto.full_clean()
        except ValidationError as ex:
            raise ErrorNegocio(ex.message_dict)
        except (TypeError, ValueError):
            raise ErrorNegocio("Formato de datos inválido")
        self.validar(objeto)
        objeto.save()
        objeto.refresh_from_db()
        return objeto

    def validar(self, objeto):
        pass

    def a_dict(self, objeto):
        return {"id": objeto.id, **model_to_dict(objeto)}


class DepartamentoService(Servicio):
    modelo = Departamento
    campos = ["nombre", "descripcion"]


class PuestoService(Servicio):
    modelo = Puesto
    campos = ["nombre", "salario_base", "departamento_id"]

    def validar(self, puesto):
        if puesto.salario_base <= 0:
            raise ErrorNegocio("El salario base debe ser mayor que cero")


class EmpleadoService(Servicio):
    modelo = Empleado
    campos = ["nombre", "puesto_id", "salario", "fecha_contratacion"]

    def validar(self, empleado):
        if empleado.salario < empleado.puesto.salario_base:
            raise ErrorNegocio("El salario es menor al salario base del puesto")


class ResumenService:
    """Datos agregados para el panel principal de la web."""

    def obtener(self):
        from django.db.models import Count, Sum

        por_departamento = (
            Departamento.objects.annotate(total=Count('puestos__empleados'))
            .order_by('-total', 'nombre')
        )
        nomina = Empleado.objects.aggregate(t=Sum('salario'))['t'] or 0
        return {
            'departamentos': Departamento.objects.count(),
            'puestos': Puesto.objects.count(),
            'empleados': Empleado.objects.count(),
            'nomina': nomina,
            'por_departamento': por_departamento,
        }
