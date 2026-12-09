
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction, connection, DatabaseError
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password
from .models import Donantes, Alimentos
from datetime import datetime
from django.utils import timezone
from datetime import timedelta
from django.utils import timezone



def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect('panel')

    error = None

    if request.method == 'POST':
        usuario = request.POST.get('usuario')
        contrasena = request.POST.get('contrasena')

        user = authenticate(
            request,
            username=usuario,
            password=contrasena
        )

        if user is not None:
            login(request, user)
            return redirect('panel')
        else:
            error = 'Usuario o contraseña incorrectos.'

    return render(request, 'banco/login.html', {'error': error})



@login_required(login_url='login')
def panel(request):

    from .models import UsuarioOrganizacion

    if request.user.is_superuser:
        rol = 'Administrador'
    elif request.user.groups.filter(name='Administrador').exists():
        rol = 'Administrador'
    elif request.user.groups.filter(name='Almacenista').exists():
        rol = 'Almacenista'
    elif request.user.groups.filter(name='Representante').exists():
        rol = 'Representante'
    else:
        rol = 'Sin rol asignado'

    organizacion = None

    if rol == 'Representante':
        relacion = UsuarioOrganizacion.objects.select_related(
            'idorganizacion'
        ).filter(idusuario=request.user).first()

        if relacion:
            organizacion = relacion.idorganizacion

    return render(request, 'banco/panel.html', {
        'rol': rol,
        'usuario': request.user.username,
        'organizacion': organizacion
    })



@login_required(login_url='login')
def cerrar_sesion(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')

    return redirect('panel')


@login_required(login_url='login')
def lista_alimentos(request):

    # Verificar que el usuario sea administrador
    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Alimentos

    alimentos = Alimentos.objects.all().order_by('idalimento')

    return render(request, 'banco/alimentos.html', {
    'alimentos': alimentos,
    'error': request.GET.get('error')
})


@login_required(login_url='login')
def crear_alimento(request):

    # Verificar que el usuario sea administrador
    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Alimentos

    error = None

    if request.method == 'POST':

        nombre = request.POST.get('nombre', '').strip()
        unidad = request.POST.get('unidad', '').strip()

        if not nombre or not unidad:
            error = 'Todos los campos son obligatorios.'

        elif len(nombre) > 100:
            error = 'El nombre no puede superar los 100 caracteres.'

        elif len(unidad) > 15:
            error = 'La unidad no puede superar los 15 caracteres.'

        else:
            Alimentos.objects.create(
                nombre=nombre,
                unidad=unidad
            )

            return redirect('lista_alimentos')

    return render(request, 'banco/crear_alimento.html', {
        'error': error
    })


@login_required(login_url='login')
def editar_alimento(request, id):

    # Verificar que el usuario sea administrador
    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Alimentos

    alimento = Alimentos.objects.filter(idalimento=id).first()

    if alimento is None:
        return redirect('lista_alimentos')

    error = None

    if request.method == 'POST':

        nombre = request.POST.get('nombre', '').strip()
        unidad = request.POST.get('unidad', '').strip()

        if not nombre or not unidad:
            error = 'Todos los campos son obligatorios.'

        elif len(nombre) > 100:
            error = 'El nombre no puede superar los 100 caracteres.'

        elif len(unidad) > 15:
            error = 'La unidad no puede superar los 15 caracteres.'

        else:
            alimento.nombre = nombre
            alimento.unidad = unidad
            alimento.save()

            return redirect('lista_alimentos')

    return render(request, 'banco/editar_alimento.html', {
        'alimento': alimento,
        'error': error
    })

@login_required(login_url='login')
def lista_donantes(request):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Donantes

    donantes = Donantes.objects.all().order_by('iddonante')

    return render(request, 'banco/donantes.html', {
    'donantes': donantes,
    'error': request.GET.get('error')
})

@login_required(login_url='login')
def crear_donante(request):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Donantes

    error = None

    if request.method == 'POST':

        nombre = request.POST.get('nombre', '').strip()
        correo = request.POST.get('correo', '').strip()

        if not nombre or not correo:
            error = 'Todos los campos son obligatorios.'

        elif len(nombre) > 100:
            error = 'El nombre no puede superar los 100 caracteres.'

        elif len(correo) > 150:
            error = 'El correo no puede superar los 150 caracteres.'

        else:
            Donantes.objects.create(
                nombre=nombre,
                correo=correo,
                identificadorfiscal=None
            )

            return redirect('lista_donantes')

    return render(request, 'banco/crear_donante.html', {
        'error': error
    })

@login_required(login_url='login')
def editar_donante(request, id):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Donantes


    donante = Donantes.objects.filter(iddonante=id).first()

    if donante is None:
        return redirect('lista_donantes')

    error = None

    if request.method == 'POST':

        nombre = request.POST.get('nombre', '').strip()
        correo = request.POST.get('correo', '').strip()

        if not nombre or not correo:
            error = 'Todos los campos son obligatorios.'

        elif len(nombre) > 100:
            error = 'El nombre no puede superar los 100 caracteres.'

        elif len(correo) > 150:
            error = 'El correo no puede superar los 150 caracteres.'

        else:
            donante.nombre = nombre
            donante.correo = correo
            donante.save()

            return redirect('lista_donantes')

    return render(request, 'banco/editar_donante.html', {
        'donante': donante,
        'error': error
    })

@login_required(login_url='login')
def eliminar_donante(request, id):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Donantes

    donante = Donantes.objects.filter(iddonante=id).first()

    if donante is None:
        return redirect('lista_donantes')

    if request.method == 'POST':

        try:
            with transaction.atomic():
                donante.delete()

            return redirect('lista_donantes')

        except IntegrityError:
            return redirect('/donantes/?error=relacionado')

    return redirect('lista_donantes')


@login_required(login_url='login')
def eliminar_alimento(request, id):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Alimentos

    alimento = Alimentos.objects.filter(idalimento=id).first()

    if alimento is None:
        return redirect('lista_alimentos')

    if request.method == 'POST':

        try:
            with transaction.atomic():
                alimento.delete()

            return redirect('lista_alimentos')

        except IntegrityError:
            return redirect('/alimentos/?error=relacionado')

    return redirect('lista_alimentos')

@login_required(login_url='login')
def lista_organizaciones(request):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Organizaciones

    organizaciones = Organizaciones.objects.all().order_by('idorganizacion')

    return render(request, 'banco/organizaciones.html', {
        'organizaciones': organizaciones,
        'error': request.GET.get('error')
    })


@login_required(login_url='login')
def crear_organizacion(request):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Organizaciones

    error = None

    if request.method == 'POST':

        nombre = request.POST.get('nombre', '').strip()
        zona = request.POST.get('zona', '').strip()

        if not nombre or not zona:
            error = 'Todos los campos son obligatorios.'

        elif len(nombre) > 120:
            error = 'El nombre no puede superar los 120 caracteres.'

        elif len(zona) > 80:
            error = 'La zona no puede superar los 80 caracteres.'

        else:
            Organizaciones.objects.create(
                nombre=nombre,
                zona=zona,
                documento=None
            )

            return redirect('lista_organizaciones')

    return render(request, 'banco/formulario_organizacion.html', {
    'error': error,
    'organizacion': None,
    'titulo': 'Registrar organización'
})


@login_required(login_url='login')
def editar_organizacion(request, id):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Organizaciones

    organizacion = Organizaciones.objects.filter(
        idorganizacion=id
    ).first()

    if organizacion is None:
        return redirect('lista_organizaciones')

    error = None

    if request.method == 'POST':

        nombre = request.POST.get('nombre', '').strip()
        zona = request.POST.get('zona', '').strip()

        if not nombre or not zona:
            error = 'Todos los campos son obligatorios.'

        elif len(nombre) > 120:
            error = 'El nombre no puede superar los 120 caracteres.'

        elif len(zona) > 80:
            error = 'La zona no puede superar los 80 caracteres.'

        else:
            organizacion.nombre = nombre
            organizacion.zona = zona
            organizacion.save()

            return redirect('lista_organizaciones')

    return render(request, 'banco/formulario_organizacion.html', {
        'organizacion': organizacion,
        'error': error,
        'titulo': 'Editar organización'
    })


@login_required(login_url='login')
def eliminar_organizacion(request, id):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    from .models import Organizaciones

    organizacion = Organizaciones.objects.filter(
        idorganizacion=id
    ).first()

    if organizacion is None:
        return redirect('lista_organizaciones')

    if request.method == 'POST':

        try:
            with transaction.atomic():
                organizacion.delete()

            return redirect('lista_organizaciones')

        except IntegrityError:
            return redirect('/organizaciones/?error=relacionado')

    return redirect('lista_organizaciones')

@login_required(login_url='login')
def lista_solicitudes(request):

    from .models import Solicitudes

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    es_almacenista = request.user.groups.filter(
        name='Almacenista'
    ).exists()

    if not es_administrador and not es_almacenista:
        return redirect('panel')

    solicitudes = Solicitudes.objects.select_related(
        'idorganizacion'
    ).order_by('-folio')

    return render(request, 'banco/solicitudes.html', {
        'solicitudes': solicitudes
    })



@login_required(login_url='login')
def nueva_solicitud(request):

    from .models import UsuarioOrganizacion, Detallesolicitudes

    # Verificar que el usuario sea representante
    es_representante = request.user.groups.filter(
        name='Representante'
    ).exists()

    if not es_representante:
        return redirect('panel')

    # Buscar la organización asignada al representante
    relacion = UsuarioOrganizacion.objects.filter(
        idusuario=request.user
    ).first()

    if not relacion:
        messages.error(
            request,
            'Tu usuario no tiene una organización asignada.'
        )
        return redirect('panel')

    alimentos = Alimentos.objects.all().order_by('idalimento')

    if request.method == 'POST':

        fecha = request.POST.get('fecha', '')
        alimentos_ids = request.POST.getlist('alimento')
        cantidades = request.POST.getlist('cantidad')

        if not fecha or not alimentos_ids or not cantidades:
            messages.error(
                request,
                'Completa la fecha y agrega al menos un alimento.'
            )

        elif len(alimentos_ids) != len(cantidades):
            messages.error(
                request,
                'Verifica los alimentos y sus cantidades.'
            )

        else:
            # Validar la fecha de solicitud
            try:
                fecha_obj = datetime.strptime(fecha, '%Y-%m-%d').date()

                if fecha_obj < timezone.localdate():
                    messages.error(
                        request,
                        'La fecha de solicitud no puede ser anterior al día actual.'
                    )

                else:
                    detalles = []

                    # Validar alimentos y cantidades
                    for id_alimento, cantidad in zip(alimentos_ids, cantidades):

                        id_alimento = int(id_alimento)
                        cantidad = int(cantidad)

                        if cantidad <= 0:
                            raise ValueError

                        if cantidad > 500:
                            messages.error(
                                request,
                                'La cantidad máxima permitida por alimento es de 500 unidades.'
                            )
                            raise StopIteration

                        detalles.append((id_alimento, cantidad))

                    # Comprobar que los alimentos existan
                    ids_validos = {
                        alimento.idalimento
                        for alimento in alimentos
                    }

                    if any(id_alimento not in ids_validos
                           for id_alimento, cantidad in detalles):

                        messages.error(
                            request,
                            'Uno de los alimentos seleccionados no es válido.'
                        )

                    else:
                        with transaction.atomic():

                            # Registrar la solicitud
                            with connection.cursor() as cursor:

                                cursor.execute(
                                    """
                                    EXEC dbo.sp_RegistrarSolicitud
                                        @IdOrganizacion = %s,
                                        @Fecha = %s
                                    """,
                                    [
                                        relacion.idorganizacion_id,
                                        fecha
                                    ]
                                )

                                resultado = None

                                while cursor.description is None:
                                    if not cursor.nextset():
                                        break

                                if cursor.description is not None:
                                    resultado = cursor.fetchone()

                                if not resultado:
                                    raise DatabaseError(
                                        'No se obtuvo el identificador de la solicitud.'
                                    )

                                id_solicitud = resultado[0]

                            # Registrar los alimentos solicitados
                            for id_alimento, cantidad in detalles:

                                Detallesolicitudes.objects.create(
                                    idsolicitud_id=id_solicitud,
                                    idalimento_id=id_alimento,
                                    cantidad=cantidad
                                )

                        messages.success(
                            request,
                            'La solicitud se registró correctamente.'
                        )

                        return redirect('nueva_solicitud')

            except ValueError:
                messages.error(
                    request,
                    'Las cantidades deben ser números enteros mayores que cero.'
                )

            except StopIteration:
                pass

            except DatabaseError as error:
                print("ERROR AL REGISTRAR SOLICITUD:", repr(error))

                messages.error(
                    request,
                    'No se pudo registrar la solicitud. Revisa la terminal.'
                )

    return render(request, 'banco/nueva_solicitud.html', {
    'alimentos': alimentos,
    'hoy': timezone.localdate().isoformat()
})


@login_required(login_url='login')
def historial_solicitudes(request):

    from .models import UsuarioOrganizacion, Solicitudes, Detallesolicitudes

    # Verificar que sea representante
    if not request.user.groups.filter(name='Representante').exists():
        return redirect('panel')

    # Buscar su organización
    relacion = UsuarioOrganizacion.objects.filter(
        idusuario=request.user
    ).first()

    if not relacion:
        messages.error(request, 'Tu usuario no tiene una organización asignada.')
        return redirect('panel')

    # Consultar únicamente las solicitudes de su organización
    solicitudes = Solicitudes.objects.filter(
        idorganizacion_id=relacion.idorganizacion_id
    ).order_by('-folio')

    historial = []

    for solicitud in solicitudes:
        detalles = Detallesolicitudes.objects.filter(
            idsolicitud_id=solicitud.idsolicitud
        ).select_related('idalimento')

        historial.append({
            'solicitud': solicitud,
            'detalles': detalles
        })

    return render(request, 'banco/historial_solicitudes.html', {
        'historial': historial,
        'organizacion': relacion.idorganizacion
    })


@login_required(login_url='login')
def lista_usuarios(request):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    usuarios = User.objects.prefetch_related('groups').order_by('id')

    return render(request, 'banco/usuarios.html', {
        'usuarios': usuarios
    })


@login_required(login_url='login')
def crear_usuario(request):

    from .models import Organizaciones, UsuarioOrganizacion

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    grupos = Group.objects.filter(
        name__in=['Administrador', 'Almacenista', 'Representante']
    )

    organizaciones = Organizaciones.objects.all().order_by('idorganizacion')

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirmar_password = request.POST.get('confirmar_password', '')
        rol = request.POST.get('rol', '')
        id_organizacion = request.POST.get('organizacion', '')

        if not username or not password or not confirmar_password:
            messages.error(request, 'Completa todos los campos obligatorios.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Ese nombre de usuario ya está registrado.')

        elif password != confirmar_password:
            messages.error(request, 'Las contraseñas no coinciden.')

        else:
            grupo = grupos.filter(name=rol).first()

            if not grupo:
                messages.error(request, 'Selecciona un rol válido.')

            else:
                organizacion = None

                if rol == 'Representante':
                    organizacion = Organizaciones.objects.filter(
                        pk=id_organizacion
                    ).first()

                    if not organizacion:
                        messages.error(
                            request,
                            'Selecciona una organización para el representante.'
                        )

                if rol != 'Representante' or organizacion:

                    try:
                        validate_password(password)

                        with transaction.atomic():

                            usuario = User.objects.create_user(
                                username=username,
                                email=email,
                                password=password
                            )

                            usuario.groups.add(grupo)

                            if rol == 'Representante':
                                UsuarioOrganizacion.objects.create(
                                    idusuario=usuario,
                                    idorganizacion=organizacion
                                )

                        messages.success(
                            request,
                            'Usuario registrado correctamente.'
                        )

                        return redirect('lista_usuarios')

                    except ValidationError as error:
                        for mensaje in error.messages:
                            messages.error(request, mensaje)

    return render(request, 'banco/crear_usuario.html', {
        'grupos': grupos,
        'organizaciones': organizaciones
    })



@login_required(login_url='login')
def editar_usuario(request, id):

    from .models import Organizaciones, UsuarioOrganizacion

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    if not es_administrador:
        return redirect('panel')

    usuario = User.objects.filter(id=id).first()

    if not usuario:
        messages.error(request, 'El usuario no existe.')
        return redirect('lista_usuarios')

    grupos = Group.objects.filter(
        name__in=['Administrador', 'Almacenista', 'Representante']
    )

    organizaciones = Organizaciones.objects.all().order_by('idorganizacion')

    grupo_actual = usuario.groups.first()

    relacion_actual = UsuarioOrganizacion.objects.filter(
        idusuario=usuario
    ).first()

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        rol = request.POST.get('rol', '')
        id_organizacion = request.POST.get('organizacion', '')

        if not username:
            messages.error(request, 'El nombre de usuario es obligatorio.')

        elif User.objects.filter(username=username).exclude(id=id).exists():
            messages.error(request, 'Ese nombre de usuario ya está registrado.')

        else:
            grupo = grupos.filter(name=rol).first()

            if not grupo:
                messages.error(request, 'Selecciona un rol válido.')

            elif usuario.id == request.user.id and (
                rol != (grupo_actual.name if grupo_actual else '') or
                'is_active' not in request.POST
            ):
                messages.error(
                    request,
                    'No puedes cambiar tu propio rol ni desactivar tu cuenta.'
                )

            else:
                organizacion = None

                if rol == 'Representante':
                    organizacion = Organizaciones.objects.filter(
                        pk=id_organizacion
                    ).first()

                    if not organizacion:
                        messages.error(
                            request,
                            'Selecciona una organización para el representante.'
                        )

                if rol != 'Representante' or organizacion:

                    with transaction.atomic():

                        usuario.username = username
                        usuario.email = email

                        if usuario.id != request.user.id:
                            usuario.is_active = 'is_active' in request.POST
                            usuario.groups.set([grupo])

                        usuario.save()

                        if rol == 'Representante':
                            UsuarioOrganizacion.objects.update_or_create(
                                idusuario=usuario,
                                defaults={
                                    'idorganizacion': organizacion
                                }
                            )
                        else:
                            UsuarioOrganizacion.objects.filter(
                                idusuario=usuario
                            ).delete()

                    messages.success(
                        request,
                        'Usuario actualizado correctamente.'
                    )

                    return redirect('lista_usuarios')

    return render(request, 'banco/editar_usuario.html', {
        'usuario': usuario,
        'grupos': grupos,
        'grupo_actual': grupo_actual,
        'organizaciones': organizaciones,
        'relacion_actual': relacion_actual
    })




@login_required(login_url='login')
def recibir_lote(request):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    es_almacenista = request.user.groups.filter(
        name='Almacenista'
    ).exists()

    if not es_administrador and not es_almacenista:
        return redirect('panel')

    donantes = Donantes.objects.all().order_by('iddonante')
    alimentos = Alimentos.objects.all().order_by('idalimento')

    if request.method == 'POST':

        id_donante = request.POST.get('donante')
        id_alimento = request.POST.get('alimento')
        recepcion = timezone.localdate().isoformat()
        caducidad = request.POST.get('caducidad')
        existencia = request.POST.get('existencia')

        if not all([id_donante, id_alimento, recepcion, caducidad, existencia]):
            messages.error(request, 'Completa todos los campos.')

        else:
            try:
                existencia = int(existencia)

                if existencia <= 0:
                    messages.error(
                        request,
                        'La cantidad debe ser mayor que cero.'
                    )

                elif existencia > 500:
                    messages.error(
                        request,
                        'La cantidad máxima permitida por lote es de 500 unidades.'
                    )

                elif caducidad < recepcion:
                    messages.error(
                        request,
                        'La fecha de caducidad no puede ser anterior a la recepción.'
                    )

                elif caducidad < (timezone.localdate() + timedelta(days=15)).isoformat():
                    messages.error(
                        request,
                        'No se pueden recibir alimentos cuya fecha de caducidad sea menor a 15 días a partir de hoy.'
                    )


                else:
                    with connection.cursor() as cursor:
                        cursor.execute(
                            """
                            EXEC dbo.sp_RecibirLote
                                @IdDonante = %s,
                                @IdAlimento = %s,
                                @Recepcion = %s,
                                @Caducidad = %s,
                                @Existencia = %s
                            """,
                            [
                                id_donante,
                                id_alimento,
                                recepcion,
                                caducidad,
                                existencia
                            ]
                        )

                    messages.success(
                        request,
                        'El lote se recibió correctamente.'
                    )

                    return redirect('recibir_lote')

            except ValueError:
                messages.error(
                    request,
                    'La cantidad debe ser un número entero válido.'
                )

            except DatabaseError:
                messages.error(
                    request,
                    'No se pudo registrar el lote. Verifica los datos e inténtalo nuevamente.'
                )

    return render(request, 'banco/recibir_lote.html', {
    'donantes': donantes,
    'alimentos': alimentos,
    'fecha_actual': timezone.localdate().isoformat(),
    'fecha_minima_caducidad': (
        timezone.localdate() + timedelta(days=15)
    ).isoformat()
})


@login_required(login_url='login')
def lista_inventario(request):

    from .models import Lotes

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    es_almacenista = request.user.groups.filter(
        name='Almacenista'
    ).exists()

    if not es_administrador and not es_almacenista:
        return redirect('panel')

    lotes = Lotes.objects.select_related(
        'iddonante',
        'idalimento'
    ).order_by('idlote')

    return render(request, 'banco/inventario.html', {
        'lotes': lotes
    })



@login_required(login_url='login')
def cumplir_solicitud(request, id):

    from .models import Solicitudes

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    es_almacenista = request.user.groups.filter(
        name='Almacenista'
    ).exists()

    if not es_administrador and not es_almacenista:
        return redirect('panel')

    if request.method == 'POST':

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    EXEC dbo.sp_CumplirSolicitud
                        @IdSolicitud = %s
                """, [id])

            messages.success(
                request,
                'La solicitud se cumplió correctamente.'
            )

        except DatabaseError as e:

            error_sql = str(e)

            if '50023' in error_sql:
                messages.error(
                    request,
                    'No se puede confirmar esta solicitud porque no contiene alimentos solicitados.'
                )

            else:
                messages.error(
                    request,
                    'No se pudo cumplir la solicitud. Verifica que tenga inventario suficiente.'
                )

    return redirect('lista_solicitudes')




@login_required(login_url='login')
def detalle_solicitud(request, id):

    from django.shortcuts import get_object_or_404
    from django.utils import timezone
    from .models import Solicitudes, Detallesolicitudes, Lotes

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    es_almacenista = request.user.groups.filter(
        name='Almacenista'
    ).exists()

    if not es_administrador and not es_almacenista:
        return redirect('panel')

    solicitud = get_object_or_404(
        Solicitudes,
        idsolicitud=id
    )

    detalles = Detallesolicitudes.objects.filter(
        idsolicitud=solicitud
    ).select_related('idalimento')

    productos = []
    inventario_suficiente = detalles.exists()

    for detalle in detalles:

        lotes = Lotes.objects.filter(
            idalimento_id=detalle.idalimento_id,
            existencia__gt=0,
            caducidad__gte=timezone.localdate()
        ).select_related(
            'iddonante'
        ).order_by(
            'caducidad',
            'idlote'
        )

        disponible = sum(
            lote.existencia for lote in lotes
        )

        suficiente = disponible >= detalle.cantidad

        if not suficiente:
            inventario_suficiente = False

        productos.append({
            'detalle': detalle,
            'lotes': lotes,
            'disponible': disponible,
            'suficiente': suficiente
        })

    return render(request, 'banco/detalle_solicitud.html', {
        'solicitud': solicitud,
        'productos': productos,
        'inventario_suficiente': inventario_suficiente
    })



@login_required(login_url='login')
def trazabilidad(request):

    es_administrador = (
        request.user.is_superuser or
        request.user.groups.filter(name='Administrador').exists()
    )

    es_almacenista = request.user.groups.filter(
        name='Almacenista'
    ).exists()

    if not es_administrador and not es_almacenista:
        return redirect('panel')

    resultados = []
    folio = ''
    error = None
    busqueda_realizada = False

    if request.method == 'GET' and request.GET.get('folio'):

        folio = request.GET.get('folio').strip()
        busqueda_realizada = True

        try:
            numero_folio = int(folio)

            if numero_folio <= 0:
                raise ValueError

            with connection.cursor() as cursor:

                cursor.execute("""
                    EXEC dbo.sp_TrazarSalida
                        @Folio = %s
                """, [numero_folio])

                # Buscar el conjunto de resultados del procedimiento
                while cursor.description is None:
                    if not cursor.nextset():
                        break

                if cursor.description is not None:
                    columnas = [
                        columna[0]
                        for columna in cursor.description
                    ]

                    resultados = [
                        dict(zip(columnas, fila))
                        for fila in cursor.fetchall()
                    ]

            if not resultados:
                error = 'No se encontraron entregas para ese folio.'

        except ValueError:
            error = 'Ingresa un folio numérico válido.'

        except DatabaseError:
            error = 'Ocurrió un error al consultar la trazabilidad.'

    return render(request, 'banco/trazabilidad.html', {
        'resultados': resultados,
        'folio': folio,
        'error': error,
        'busqueda_realizada': busqueda_realizada
    })