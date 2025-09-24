odoo.define('website_sale_booking_deposit.payment_form', function (require) {
'use strict';

var publicWidget = require('web.public.widget');

publicWidget.registry.WebsiteSaleBookingDeposit = publicWidget.Widget.extend({
    selector: '#booking_deposit_options_wrapper',
    events: {
        'change input[name="payment_option"]': '_onPaymentOptionChange',
    },

    /**
     * @override
     */
    start: function () {
        this._super.apply(this, arguments);
        this._updateTransactionAmount(); // Ensure correct amount on load
    },

    //--------------------------------------------------------------------------
    // Private
    //--------------------------------------------------------------------------

    /**
     * @private
     */
    _updateTransactionAmount: function () {
        const $checkedOption = this.$('input[name="payment_option"]:checked');
        if (!$checkedOption.length) {
            return;
        }

        const option = $checkedOption.val();
        const $amountTotalEl = $('.oe_website_sale .o_payment_total_amount .oe_currency_value');
        let newAmount = 0.0;
        
        // El monto total a pagar debe reflejarse en el resumen del pedido
        // y también debe ser el que se procese
        if (option === 'deposit') {
            newAmount = parseFloat($('#booking_deposit_amount').val());
        } else {
            newAmount = parseFloat($('#booking_total_amount').val());
        }

        // Formatear el monto para mostrarlo correctamente
        // Esta es una forma simple, Odoo usa un sistema más complejo que podemos
        // instanciar si fuera necesario.
        const formattedAmount = newAmount.toLocaleString(
            'en-US', // Odoo's lang format can be used here for more accuracy
            { minimumFractionDigits: 2, maximumFractionDigits: 2 }
        );
        $amountTotalEl.text(formattedAmount);
    },

    //--------------------------------------------------------------------------
    // Handlers
    //--------------------------------------------------------------------------

    /**
     * @private
     * @param {Event} ev
     */
    _onPaymentOptionChange: function (ev) {
        this._updateTransactionAmount();
    },
});

return publicWidget.registry.WebsiteSaleBookingDeposit;
});
