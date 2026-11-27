import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";

patch(PaymentScreen.prototype, {
    async addNewPaymentLine(paymentMethod) {
        // El depósito debe quedar con el medio real por el que entró el dinero.
        if (this.currentOrder.es_abono && paymentMethod.type === "pay_later") {
            this.dialog.add(AlertDialog, {
                title: _t("Abono de cliente"),
                body: _t("Elija el medio con el que el cliente entrega el dinero."),
            });
            return false;
        }
        return super.addNewPaymentLine(...arguments);
    },
});
