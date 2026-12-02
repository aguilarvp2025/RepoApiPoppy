// Poppy RH - validaciones, efectos y utilidades de la interfaz web.
document.addEventListener('DOMContentLoaded', () => {
    avisos();
    contadores();
    barras();
    buscador();
    confirmarEliminar();
    validarFormulario();
});

/* ---- Avisos: cerrar con la X y desaparecer solos ---- */
function avisos() {
    document.querySelectorAll('.avisos .aviso').forEach(aviso => {
        const cerrar = () => {
            aviso.classList.add('saliendo');
            setTimeout(() => aviso.remove(), 400);
        };
        aviso.querySelector('.aviso-cerrar').addEventListener('click', cerrar);
        if (aviso.classList.contains('aviso-success')) setTimeout(cerrar, 4000);
    });
}

/* ---- Efecto: los números del panel cuentan hasta su valor ---- */
function contadores() {
    document.querySelectorAll('[data-contar]').forEach(el => {
        const meta = parseInt(el.dataset.contar, 10);
        if (isNaN(meta) || meta === 0) return;
        const pasos = 25;
        let actual = 0;
        const timer = setInterval(() => {
            actual++;
            el.textContent = Math.round(meta * actual / pasos);
            if (actual >= pasos) clearInterval(timer);
        }, 25);
    });
}

/* ---- Efecto: barras de empleados por departamento ---- */
function barras() {
    const rellenos = document.querySelectorAll('.barra-relleno');
    rellenos.forEach(b => {
        const total = parseInt(b.dataset.total, 10) || 0;
        const valor = parseInt(b.dataset.valor, 10) || 0;
        const porcentaje = total ? (valor / total) * 100 : 0;
        setTimeout(() => { b.style.width = porcentaje + '%'; }, 100);
    });
}

/* ---- Búsqueda en vivo sobre la tabla ---- */
function buscador() {
    const input = document.getElementById('buscador');
    const tabla = document.getElementById('tabla');
    if (!input || !tabla) return;
    const aviso = document.getElementById('sin-resultados');
    input.addEventListener('input', () => {
        const texto = input.value.trim().toLowerCase();
        let visibles = 0;
        tabla.querySelectorAll('tbody tr').forEach(fila => {
            const coincide = fila.textContent.toLowerCase().includes(texto);
            fila.hidden = !coincide;
            if (coincide) visibles++;
        });
        aviso.hidden = visibles > 0;
    });
}

/* ---- Confirmación antes de eliminar (con <dialog>) ---- */
function confirmarEliminar() {
    const dialogo = document.getElementById('dialogo-confirmar');
    if (!dialogo || typeof dialogo.showModal !== 'function') return;
    document.querySelectorAll('form[data-confirmar]').forEach(form => {
        form.addEventListener('submit', evento => {
            if (form.dataset.confirmado) return;
            evento.preventDefault();
            document.getElementById('dialogo-texto').textContent =
                form.dataset.confirmar + ' Esta acción no se puede deshacer.';
            dialogo.returnValue = '';
            dialogo.showModal();
            dialogo.addEventListener('close', () => {
                if (dialogo.returnValue === 'ok') {
                    form.dataset.confirmado = '1';
                    form.submit();
                }
            }, { once: true });
        });
    });
}

/* ---- Validaciones del formulario (antes de enviar al servidor) ---- */
function validarFormulario() {
    const form = document.getElementById('formulario');
    if (!form) return;

    const mostrar = (input, mensaje) => {
        const campo = input.closest('.campo');
        campo.classList.toggle('invalido', Boolean(mensaje));
        campo.querySelector('.error-campo').textContent = mensaje || '';
        return !mensaje;
    };

    const validar = input => {
        const valor = input.value.trim();

        if (input.required && valor === '') return mostrar(input, 'Este campo es obligatorio.');

        if (input.type === 'text' && valor !== '' && valor.length < 2 && input.name === 'nombre')
            return mostrar(input, 'El nombre debe tener al menos 2 caracteres.');

        if (input.type === 'number' && valor !== '') {
            const numero = parseFloat(valor);
            if (isNaN(numero) || numero <= 0) return mostrar(input, 'Debe ser un número mayor que cero.');
            if (numero > 99999999.99) return mostrar(input, 'El monto es demasiado grande.');
        }

        if (input.type === 'date' && valor !== '') {
            const hoy = new Date().toISOString().slice(0, 10);
            if (valor > hoy) return mostrar(input, 'La fecha de contratación no puede ser futura.');
        }

        // Regla de negocio: el salario no puede ser menor al salario base del puesto
        if (input.name === 'salario') {
            const puesto = form.querySelector('[name="puesto_id"]');
            const opcion = puesto && puesto.selectedOptions[0];
            const base = opcion && opcion.dataset.base ? parseFloat(opcion.dataset.base) : null;
            if (base !== null && valor !== '' && parseFloat(valor) < base)
                return mostrar(input, 'El salario no puede ser menor al salario base del puesto ($' + base.toFixed(2) + ').');
        }

        return mostrar(input, '');
    };

    const campos = form.querySelectorAll('input[name], select[name]');
    campos.forEach(input => {
        input.addEventListener('blur', () => validar(input));
        input.addEventListener('input', () => validar(input));
    });

    // Al elegir puesto, sugerir su salario base y revalidar
    const puesto = form.querySelector('[name="puesto_id"]');
    const salario = form.querySelector('[name="salario"]');
    if (puesto && salario) {
        puesto.addEventListener('change', () => {
            const base = puesto.selectedOptions[0].dataset.base;
            if (base && salario.value.trim() === '') salario.value = base;
            validar(salario);
        });
    }

    form.addEventListener('submit', evento => {
        let todoBien = true;
        campos.forEach(input => { if (!validar(input)) todoBien = false; });
        if (!todoBien) {
            evento.preventDefault();
            const primero = form.querySelector('.campo.invalido input, .campo.invalido select');
            if (primero) primero.focus();
            return;
        }
        const boton = form.querySelector('button[type="submit"]');
        boton.disabled = true;
        boton.textContent = 'Guardando…';
    });
}
