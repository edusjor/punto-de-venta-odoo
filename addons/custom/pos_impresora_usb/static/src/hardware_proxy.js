import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { HardwareProxy } from "@point_of_sale/app/services/hardware_proxy_service";

patch(HardwareProxy.prototype, {
    async openCashbox(action = false) {
        if (!this.pos.config.impresora_usb) {
            return super.openCashbox(...arguments);
        }
        try {
            await this.printer.openCashbox();
            if (action) {
                this.pos.logEmployeeMessage(action, "CASH_DRAWER_ACTION");
            }
        } catch (error) {
            // La venta sigue su curso: el dinero se puede guardar abriendo con la llave.
            console.warn("impresora-usb:", error);
            this.pos.notification.add(
                _t("No se pudo abrir la caja. Revise la impresora o use Conectar impresora USB."),
                { type: "danger" }
            );
        }
    },
});
