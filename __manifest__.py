# -*- coding: utf-8 -*-
{
    'name': "Website Sale Booking Deposit",
    'summary': """
        Allows customers to pay a deposit for booking services
        on the website and pay the rest at the Point of Sale.""",
    'description': """
        This module enhances Odoo eCommerce by adding the functionality for customers
        to pay a percentage-based deposit for specific products (booking services).
        The final settlement is handled in the POS.
    """,
    'author': "PopStudioMX (Revisado y optimizado)",
    'website': "https://www.popstudiomx.com",
    'category': 'Sales/eCommerce',
    'version': '18.0.1.0.1', # Incremento de versión
    'depends': [
        'website_sale',
        'sale_management',
        'account',
        'point_of_sale',
    ],
    'data': [
        'views/product_template_views.xml',
        'views/website_templates.xml', # Nombre corregido para coincidir
    ],
    'assets': {
        'web.assets_frontend': [
            'website_sale_booking_deposit/static/src/js/payment_form.js',
        ],
    },
    'license': 'OEEL-1',
}
