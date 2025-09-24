# -*- coding: utf-8 -*-
from odoo import models, fields, _
from odoo.exceptions import UserError

import logging
_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _process_deposit_payment(self, transaction):
        """
        Este método se encarga de crear y validar la factura de anticipo
        después de que la transacción del sitio web se confirma.
        """
        self.ensure_one()
        
        # Obtener el porcentaje del contexto o de la transacción
        deposit_percentage = transaction.metadata.get('deposit_percentage')
        if not deposit_percentage:
            _logger.warning("No se encontró el porcentaje de anticipo para la SO: %s", self.name)
            return

        # Crear el asistente para el pago de anticipo (simulando el wizard)
        advance_payment_wizard = self.env['sale.advance.payment.inv'].with_context({
            'active_model': 'sale.order',
            'active_ids': [self.id],
            'active_id': self.id,
        }).create({
            'advance_payment_method': 'percentage',
            'amount': deposit_percentage,
        })

        # Ejecutar la creación de la factura
        try:
            advance_payment_wizard.create_invoices()
        except UserError as e:
            _logger.error("Error al crear la factura de anticipo para la SO %s: %s", self.name, e)
            return
        
        # Encontrar la factura recién creada
        invoice = self.invoice_ids.filtered(lambda inv: inv.state == 'draft')
        if not invoice:
            _logger.error("No se pudo encontrar la factura borrador para la SO %s", self.name)
            return

        invoice.action_post() # Validar la factura
        
        # Reconciliar el pago con la factura
        payment_sudo = transaction._get_payment_from_transaction()
        if payment_sudo:
            invoice.js_assign_outstanding_line(payment_sudo.line_ids.filtered(lambda l: l.account_id.account_type == 'asset_receivable')[:1].id)
            _logger.info("Factura de anticipo %s reconciliada con el pago para la SO %s", invoice.name, self.name)