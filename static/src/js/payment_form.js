odoo.define('website_sale_booking_deposit.payment_form', function (require) {
'use strict';

const publicWidget = require('web.public.widget');
const { _t } = require('web.core');
const { formatCurrency } = require('web.utils');

publicWidget.registry.WebsiteSaleBookingDeposit = publicWidget.Widget.extend({
    selector: '#booking_deposit_options_wrapper',
    events: {
        'change input[name="payment_option"]': '_onPaymentOptionChange',
    },

    async start() {
        await this._super(...arguments);
        this.orderCurrency = this.el.querySelector('#booking_total_amount').dataset.currency;
        this.orderLang = this.el.querySelector('#booking_total_amount').dataset.lang;
        this._updateTransactionAmount();
    },

    _updateTransactionAmount() {
        const checkedOption = this.el.querySelector('input[name="payment_option"]:checked');
        if (!checkedOption) {
            return;
        }

        const option = checkedOption.value;
        const amountTotalEl = document.querySelector('.oe_website_sale .o_payment_total_amount .oe_currency_value');
        let newAmount = 0.0;

        if (option === 'deposit') {
            newAmount = parseFloat(this.el.querySelector('#booking_deposit_amount').value);
        } else {
            newAmount = parseFloat(this.el.querySelector('#booking_total_amount').value);
        }
        
        // Usamos el formateador de Odoo para asegurar consistencia
        const formattedAmount = formatCurrency(newAmount, this.orderCurrency, {
            noSymbol: true, // El símbolo ya está en la plantilla
            humanReadable: true,
            lang: this.orderLang,
        });

        if (amountTotalEl) {
            amountTotalEl.textContent = formattedAmount;
        }
    },

    _onPaymentOptionChange(ev) {
        this._updateTransactionAmount();
    },
});

return publicWidget.registry.WebsiteSaleBookingDeposit;
});
