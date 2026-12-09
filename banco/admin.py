
from django.contrib import admin
from .models import (
    Donantes,
    Alimentos,
    Lotes,
    Organizaciones,
    Solicitudes,
    Detallesolicitudes,
    Salidaslote
)

# Nombres visibles en Django
Donantes._meta.verbose_name = "Donante"
Donantes._meta.verbose_name_plural = "Donantes"

Alimentos._meta.verbose_name = "Alimento"
Alimentos._meta.verbose_name_plural = "Alimentos"

Lotes._meta.verbose_name = "Lote"
Lotes._meta.verbose_name_plural = "Lotes"

Organizaciones._meta.verbose_name = "Organización"
Organizaciones._meta.verbose_name_plural = "Organizaciones"

Solicitudes._meta.verbose_name = "Solicitud"
Solicitudes._meta.verbose_name_plural = "Solicitudes"

Detallesolicitudes._meta.verbose_name = "Detalle de solicitud"
Detallesolicitudes._meta.verbose_name_plural = "Detalles de solicitudes"

Salidaslote._meta.verbose_name = "Salida por lote"
Salidaslote._meta.verbose_name_plural = "Salidas por lote"


# Administración de donantes
@admin.register(Donantes)
class DonantesAdmin(admin.ModelAdmin):
    list_display = ('iddonante', 'nombre', 'correo')
    search_fields = ('nombre', 'correo')
    ordering = ('nombre',)


# Administración de alimentos
@admin.register(Alimentos)
class AlimentosAdmin(admin.ModelAdmin):
    list_display = ('idalimento', 'nombre', 'unidad')
    search_fields = ('nombre',)
    list_filter = ('unidad',)
    ordering = ('nombre',)


# Administración de lotes
@admin.register(Lotes)
class LotesAdmin(admin.ModelAdmin):
    list_display = (
        'idlote',
        'mostrar_alimento',
        'mostrar_donante',
        'recepcion',
        'caducidad',
        'existencia'
    )
    search_fields = (
        'idalimento__nombre',
        'iddonante__nombre'
    )
    list_filter = ('recepcion', 'caducidad', 'idalimento')
    ordering = ('caducidad',)

    @admin.display(description='Alimento')
    def mostrar_alimento(self, obj):
        return obj.idalimento.nombre

    @admin.display(description='Donante')
    def mostrar_donante(self, obj):
        return obj.iddonante.nombre


# Administración de organizaciones
@admin.register(Organizaciones)
class OrganizacionesAdmin(admin.ModelAdmin):
    list_display = ('idorganizacion', 'nombre', 'zona')
    search_fields = ('nombre', 'zona')
    list_filter = ('zona',)
    ordering = ('nombre',)


# Administración de solicitudes
@admin.register(Solicitudes)
class SolicitudesAdmin(admin.ModelAdmin):
    list_display = (
        'idsolicitud',
        'folio',
        'mostrar_organizacion',
        'fecha',
        'estado'
    )
    search_fields = ('folio', 'idorganizacion__nombre')
    list_filter = ('estado', 'fecha', 'idorganizacion')
    ordering = ('-fecha',)

    @admin.display(description='Organización')
    def mostrar_organizacion(self, obj):
        return obj.idorganizacion.nombre


# Administración de detalles de solicitudes
@admin.register(Detallesolicitudes)
class DetallesolicitudesAdmin(admin.ModelAdmin):
    list_display = (
        'iddetalle',
        'mostrar_folio',
        'mostrar_alimento',
        'cantidad'
    )
    search_fields = (
        'idsolicitud__folio',
        'idalimento__nombre'
    )

    @admin.display(description='Folio de solicitud')
    def mostrar_folio(self, obj):
        return obj.idsolicitud.folio

    @admin.display(description='Alimento')
    def mostrar_alimento(self, obj):
        return obj.idalimento.nombre


# Administración de salidas por lote
@admin.register(Salidaslote)
class SalidasloteAdmin(admin.ModelAdmin):
    list_display = (
        'idsalida',
        'mostrar_folio',
        'mostrar_alimento',
        'idlote',
        'cantidad',
        'fecha'
    )
    search_fields = (
        'iddetalle__idsolicitud__folio',
        'iddetalle__idalimento__nombre'
    )
    list_filter = ('fecha',)

    @admin.display(description='Folio')
    def mostrar_folio(self, obj):
        return obj.iddetalle.idsolicitud.folio

    @admin.display(description='Alimento')
    def mostrar_alimento(self, obj):
        return obj.iddetalle.idalimento.nombre


# Personalización general del administrador
admin.site.site_header = "Sistema de Trazabilidad - Banco de Alimentos"
admin.site.site_title = "Banco de Alimentos"
admin.site.index_title = "Panel de administración"