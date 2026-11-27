import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { TicketScreen } from "@point_of_sale/app/screens/ticket_screen/ticket_screen";

patch(TicketScreen.prototype, {
    async onDoRefund() {
        const order = this.getSelectedOrder();
        if (!order || !this.getHasItemsToRefund() || !this.pos.requiresVoidReason()) {
            return super.onDoRefund(...arguments);
        }
        const reason = await this.pos.askVoidReason(_t("Motivo de la devolución"), {
            placeholder: _t("Ej.: el plato llegó frío, se cobró de más"),
            emptyBody: _t("No se hizo la devolución: hay que escribir el motivo."),
            options: [],
        });
        if (!reason) {
            return;
        }
        this._motivoDevolucion = reason;
        try {
            return await super.onDoRefund(...arguments);
        } finally {
            this._motivoDevolucion = undefined;
        }
    },

    async addAdditionalRefundInfo(order, destinationOrder) {
        await super.addAdditionalRefundInfo(...arguments);
        const reason = this._motivoDevolucion;
        if (!reason) {
            return;
        }
        // El servidor lo pasa al reporte cuando la devolución queda pagada
        destinationOrder.motivo_devolucion = reason;
        this.pos.addOrderNote(
            destinationOrder,
            _t("DEVOLUCIÓN: %(reason)s (%(who)s)", {
                reason,
                who: this.pos.getCashier()?.name || "",
            })
        );
    },
});
