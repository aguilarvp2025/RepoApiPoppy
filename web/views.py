from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from empleados.models import Departamento, Puesto
from empleados.services import (DepartamentoService, EmpleadoService,
                                ErrorNegocio, PuestoService, ResumenService)


# ---------------------------------------------------------------------------
# Configuración de cada entidad. Las vistas son genéricas y se apoyan en los
# mismos servicios (lógica de negocio y persistencia) que usa la API.
# ---------------------------------------------------------------------------

def opciones_departamentos():
    return [{'valor': d.id, 'texto': d.nombre} for d in Departamento.objects.order_by('nombre')]


def opciones_puestos():
    return [
        {'valor': p.id, 'texto': f'{p.nombre} ({p.departamento.nombre})', 'base': p.salario_base}
        for p in Puesto.objects.select_related('departamento').order_by('nombre')
    ]


ENTIDADES = {
    'departamentos': {
        'servicio': DepartamentoService(),
        'titulo': 'Departamentos',
        'singular': 'departamento',
        'columnas': ['Nombre', 'Descripción'],
        'celdas': lambda o: [o.nombre, o.descripcion or '—'],
        'campos': [
            {'name': 'nombre', 'label': 'Nombre', 'tipo': 'text', 'requerido': True, 'maxlength': 100},
            {'name': 'descripcion', 'label': 'Descripción', 'tipo': 'text', 'maxlength': 255},
        ],
    },
    'puestos': {
        'servicio': PuestoService(),
        'titulo': 'Puestos',
        'singular': 'puesto',
        'columnas': ['Nombre', 'Departamento', 'Salario base'],
        'celdas': lambda o: [o.nombre, o.departamento.nombre, f'${o.salario_base:,.2f}'],
        'campos': [
            {'name': 'nombre', 'label': 'Nombre', 'tipo': 'text', 'requerido': True, 'maxlength': 100},
            {'name': 'departamento_id', 'label': 'Departamento', 'tipo': 'select',
             'requerido': True, 'opciones': opciones_departamentos},
            {'name': 'salario_base', 'label': 'Salario base', 'tipo': 'number', 'requerido': True},
        ],
    },
    'empleados': {
        'servicio': EmpleadoService(),
        'titulo': 'Empleados',
        'singular': 'empleado',
        'columnas': ['Nombre', 'Puesto', 'Departamento', 'Salario', 'Contratación'],
        'celdas': lambda o: [o.nombre, o.puesto.nombre, o.puesto.departamento.nombre,
                             f'${o.salario:,.2f}', o.fecha_contratacion.strftime('%d/%m/%Y')],
        'campos': [
            {'name': 'nombre', 'label': 'Nombre', 'tipo': 'text', 'requerido': True, 'maxlength': 100},
            {'name': 'puesto_id', 'label': 'Puesto', 'tipo': 'select',
             'requerido': True, 'opciones': opciones_puestos},
            {'name': 'salario', 'label': 'Salario', 'tipo': 'number', 'requerido': True},
            {'name': 'fecha_contratacion', 'label': 'Fecha de contratación',
             'tipo': 'date', 'requerido': True},
        ],
    },
}


def config(entidad):
    if entidad not in ENTIDADES:
        raise Http404('Sección no encontrada')
    return ENTIDADES[entidad]


def texto_errores(ex):
    """Convierte el ErrorNegocio (texto o dict de Django) en lista de textos."""
    if isinstance(ex.mensaje, dict):
        return [f"{campo}: {' '.join(msgs)}" for campo, msgs in ex.mensaje.items()]
    return [ex.mensaje]


def obtener_o_404(servicio, id):
    try:
        return servicio.obtener(id)
    except ErrorNegocio:
        raise Http404('Registro no encontrado')


# ---------------------------------------------------------------------------
# Vistas
# ---------------------------------------------------------------------------

def inicio(request):
    return render(request, 'web/inicio.html', {'resumen': ResumenService().obtener(), 'seccion': 'inicio'})


def lista(request, entidad):
    cfg = config(entidad)
    filas = [{'id': o.id, 'celdas': cfg['celdas'](o)} for o in cfg['servicio'].listar()]
    return render(request, 'web/lista.html', {
        'cfg': cfg, 'entidad': entidad, 'filas': filas, 'seccion': entidad,
    })


def formulario(request, entidad, id=None):
    cfg = config(entidad)
    servicio = cfg['servicio']
    objeto = obtener_o_404(servicio, id) if id else None
    errores = []

    if request.method == 'POST':
        valores = {c['name']: request.POST.get(c['name'], '') for c in cfg['campos']}
        try:
            if objeto:
                servicio.actualizar(id, request.POST)
                messages.success(request, f'El {cfg["singular"]} se actualizó correctamente.')
            else:
                servicio.crear(request.POST)
                messages.success(request, f'El {cfg["singular"]} se creó correctamente.')
            return redirect('lista', entidad=entidad)
        except ErrorNegocio as ex:
            errores = texto_errores(ex)
    else:
        valores = {c['name']: ('' if objeto is None else str(getattr(objeto, c['name'])))
                   for c in cfg['campos']}

    campos = []
    for c in cfg['campos']:
        campo = dict(c, valor=valores[c['name']])
        if c['tipo'] == 'select':
            campo['opciones'] = [dict(o, seleccionada=str(o['valor']) == campo['valor'])
                                 for o in c['opciones']()]
        campos.append(campo)

    return render(request, 'web/formulario.html', {
        'cfg': cfg, 'entidad': entidad, 'campos': campos, 'errores': errores,
        'editando': objeto is not None, 'seccion': entidad,
    })


@require_POST
def eliminar(request, entidad, id):
    cfg = config(entidad)
    try:
        cfg['servicio'].eliminar(id)
        messages.success(request, f'El {cfg["singular"]} se eliminó correctamente.')
    except ErrorNegocio as ex:
        messages.error(request, texto_errores(ex)[0])
    return redirect('lista', entidad=entidad)
