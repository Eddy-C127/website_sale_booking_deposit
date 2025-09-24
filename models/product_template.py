# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    is_booking_service = fields.Boolean(
        string="Es un Servicio con Reserva",
        help="Activa esta opción si el producto permite el pago de un anticipo para reservar."
    )
    deposit_percentage = fields.Float(
        string="Porcentaje de Anticipo",
        help="El porcentaje del total a pagar como anticipo (ej: 30 para 30%)."
    )