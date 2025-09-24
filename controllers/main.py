# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.website_sale.controllers.main import WebsiteSale

class WebsiteSaleBookingDeposit(WebsiteSale):

    def _get_shop_payment_values(self, order, **kwargs):
        values = super()._get_shop_payment_values(order, **kwargs)
        booking_products = order.order_line.filtered(lambda l: l.product_id.is_booking_service)
        
        is_booking_available = bool(booking_products)
        deposit_amount = 0.0
        deposit_percentage = 0.0

        if is_booking_available:
            # Usar el porcentaje más alto si hay varios productos con reserva
            deposit_percentage = max(booking_products.mapped('product_id.deposit_percentage'))
            deposit_amount = order.amount_total * (deposit_percentage / 100)

        values.update({
            'is_booking_available': is_booking_available,
            'deposit_amount': deposit_amount,
            'deposit_percentage': deposit_percentage,
            'amount_total': order.amount_total,
            'deposit_amount_str': self._format_amount(deposit_amount, order.currency_id),
            'amount_total_str': self._format_amount(order.amount_total, order.currency_id),
        })
        return values

    @http.route('/shop/payment/transaction/<int:order_id>', type='json', auth="public", website=True)
    def payment_transaction(self, order_id, access_token, **kwargs):
        """ Sobrescribimos para ajustar el monto y pasar metadata si es un anticipo """
        order = request.env['sale.order'].sudo().browse(order_id)
        if not order or not order.has_to_be_paid() or not order._check_access_token(access_token):
            return {'error': 'invalid_order'}

        # Si el usuario eligió pagar el anticipo
        if kwargs.get('payment_option') == 'deposit':
            booking_products = order.order_line.filtered(lambda l: l.product_id.is_booking_service)
            if booking_products:
                deposit_percentage = max(booking_products.mapped('product_id.deposit_percentage'))
                amount = order.amount_total * (deposit_percentage / 100)
                
                # Pasamos el porcentaje en los metadatos para usarlo después de la transacción
                kwargs['custom_create_values'] = kwargs.get('custom_create_values', {})
                kwargs['custom_create_values']['metadata'] = {'deposit_percentage': deposit_percentage}
                
                # Llamamos al método original con el monto del anticipo
                return self._create_payment_transaction(order_id, access_token, amount=amount, **kwargs)

        # Si no, procedemos con el flujo normal (pago completo)
        return super().payment_transaction(order_id, access_token, **kwargs)
        
    def _format_amount(self, amount, currency):
        fmt = "%.{0}f".format(currency.decimal_places)
        return currency.env['ir.qweb.field.monetary'].value_to_html(amount, {'display_currency': currency})

    @http.route(['/shop/payment/validate'], type='http', auth="public", website=True, sitemap=False)
    def payment_validate(self, transaction_id=None, sale_order_id=None, **kwargs):
        """
        Después de que el pago es validado, verificamos si era un anticipo
        para invocar nuestra lógica de creación de factura.
        """
        res = super().payment_validate(transaction_id=transaction_id, sale_order_id=sale_order_id, **kwargs)
        
        order = request.env['sale.order'].sudo().browse(sale_order_id)
        if not order:
            return res

        tx = order._get_successful_transaction()
        if tx and tx.metadata.get('deposit_percentage'):
            try:
                # Confirmar la orden de venta primero
                if order.state != 'sale':
                    order.action_confirm()
                # Procesar la creación de la factura de anticipo
                order._process_deposit_payment(tx)
            except Exception as e:
                _logger.error("Error al procesar el pago de anticipo para la SO %s: %s", order.name, e)
                
        return res