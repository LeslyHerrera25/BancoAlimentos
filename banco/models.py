# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models
from django.conf import settings


class Donantes(models.Model):
    iddonante = models.AutoField(db_column='IdDonante', primary_key=True)  # Field name made lowercase.
    nombre = models.CharField(db_column='Nombre', max_length=100, db_collation='Modern_Spanish_CI_AS')  # Field name made lowercase.
    correo = models.CharField(db_column='Correo', max_length=150, db_collation='Modern_Spanish_CI_AS')  # Field name made lowercase.
    identificadorfiscal = models.BinaryField(db_column='IdentificadorFiscal', blank=True, null=True)  # Field name made lowercase.

    class Meta:
       managed = False
       db_table = 'Donantes'


class Alimentos(models.Model):
    idalimento = models.AutoField(db_column='IdAlimento', primary_key=True)  # Field name made lowercase.
    nombre = models.CharField(db_column='Nombre', max_length=100, db_collation='Modern_Spanish_CI_AS')  # Field name made lowercase.
    unidad = models.CharField(db_column='Unidad', max_length=15, db_collation='Modern_Spanish_CI_AS')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Alimentos'


class Lotes(models.Model):
    idlote = models.AutoField(db_column='IdLote', primary_key=True)  # Field name made lowercase.
    iddonante = models.ForeignKey(Donantes, models.DO_NOTHING, db_column='IdDonante')  # Field name made lowercase.
    idalimento = models.ForeignKey(Alimentos, models.DO_NOTHING, db_column='IdAlimento')  # Field name made lowercase.
    recepcion = models.DateField(db_column='Recepcion')  # Field name made lowercase.
    caducidad = models.DateField(db_column='Caducidad')  # Field name made lowercase.
    existencia = models.IntegerField(db_column='Existencia')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Lotes'


class Organizaciones(models.Model):
    idorganizacion = models.AutoField(db_column='IdOrganizacion', primary_key=True)  # Field name made lowercase.
    nombre = models.CharField(db_column='Nombre', max_length=120, db_collation='Modern_Spanish_CI_AS')  # Field name made lowercase.
    zona = models.CharField(db_column='Zona', max_length=80, db_collation='Modern_Spanish_CI_AS')  # Field name made lowercase.
    documento = models.BinaryField(db_column='Documento', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Organizaciones'


class Solicitudes(models.Model):
    idsolicitud = models.AutoField(db_column='IdSolicitud', primary_key=True)  # Field name made lowercase.
    folio = models.BigIntegerField(db_column='Folio', unique=True)  # Field name made lowercase.
    idorganizacion = models.ForeignKey(Organizaciones, models.DO_NOTHING, db_column='IdOrganizacion')  # Field name made lowercase.
    fecha = models.DateField(db_column='Fecha')  # Field name made lowercase.
    estado = models.CharField(db_column='Estado', max_length=20, db_collation='Modern_Spanish_CI_AS')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'Solicitudes'


class Detallesolicitudes(models.Model):
    iddetalle = models.AutoField(db_column='IdDetalle', primary_key=True)  # Field name made lowercase.
    idsolicitud = models.ForeignKey(Solicitudes, models.DO_NOTHING, db_column='IdSolicitud')  # Field name made lowercase.
    idalimento = models.ForeignKey(Alimentos, models.DO_NOTHING, db_column='IdAlimento')  # Field name made lowercase.
    cantidad = models.IntegerField(db_column='Cantidad')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'DetalleSolicitudes'


class Salidaslote(models.Model):
    idsalida = models.AutoField(db_column='IdSalida', primary_key=True)  # Field name made lowercase.
    iddetalle = models.ForeignKey(Detallesolicitudes, models.DO_NOTHING, db_column='IdDetalle')  # Field name made lowercase.
    idlote = models.ForeignKey(Lotes, models.DO_NOTHING, db_column='IdLote')  # Field name made lowercase.
    cantidad = models.IntegerField(db_column='Cantidad')  # Field name made lowercase.
    fecha = models.DateTimeField(db_column='Fecha')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'SalidasLote'

class UsuarioOrganizacion(models.Model):
    id = models.BigAutoField(primary_key=True)

    idorganizacion = models.ForeignKey(
        Organizaciones,
        models.DO_NOTHING,
        db_column='IdOrganizacion'
    )

    idusuario = models.ForeignKey(
        'auth.User',
        models.DO_NOTHING,
        db_column='IdUsuario'
    )

    class Meta:
        managed = False
        db_table = 'UsuarioOrganizacion'
