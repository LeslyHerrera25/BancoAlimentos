
from django.urls import path
from . import views

urlpatterns = [
    path('', views.iniciar_sesion, name='login'),
    path('panel/', views.panel, name='panel'),
    path('cerrar-sesion/', views.cerrar_sesion, name='cerrar_sesion'),
    path('alimentos/', views.lista_alimentos, name='lista_alimentos'),
    path('alimentos/nuevo/', views.crear_alimento, name='crear_alimento'),
    path('alimentos/editar/<int:id>/', views.editar_alimento, name='editar_alimento'),
    path('donantes/', views.lista_donantes, name='lista_donantes'),
    path('donantes/nuevo/', views.crear_donante, name='crear_donante'),
    path('donantes/editar/<int:id>/', views.editar_donante, name='editar_donante'),
    path('donantes/eliminar/<int:id>/', views.eliminar_donante, name='eliminar_donante'),
    path('alimentos/eliminar/<int:id>/', views.eliminar_alimento, name='eliminar_alimento'),
    path('organizaciones/', views.lista_organizaciones, name='lista_organizaciones'),
    path('organizaciones/nuevo/', views.crear_organizacion, name='crear_organizacion'),
    path('organizaciones/editar/<int:id>/', views.editar_organizacion, name='editar_organizacion'),
    path('organizaciones/eliminar/<int:id>/', views.eliminar_organizacion, name='eliminar_organizacion'),
    path('solicitudes/', views.lista_solicitudes, name='lista_solicitudes'),
    path('usuarios/', views.lista_usuarios, name='lista_usuarios'),
    path('usuarios/nuevo/', views.crear_usuario, name='crear_usuario'),
    path('usuarios/editar/<int:id>/', views.editar_usuario, name='editar_usuario'),
    path('recepcion/', views.recibir_lote, name='recibir_lote'),
    path('inventario/', views.lista_inventario, name='lista_inventario'),
    path('solicitudes/nueva/',views.nueva_solicitud,name='nueva_solicitud'),
    path('solicitudes/historial/',views.historial_solicitudes,name='historial_solicitudes'),
    path('solicitudes/cumplir/<int:id>/',views.cumplir_solicitud,name='cumplir_solicitud'),
    path('solicitudes/detalle/<int:id>/',views.detalle_solicitud,name='detalle_solicitud'),
    path('trazabilidad/',views.trazabilidad,name='trazabilidad'),

]
