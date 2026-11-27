import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { HardwareProxy } from "@point_of_sale/app/services/hardware_proxy_service";

// Debe coincidir con el puerto de herramientas/caja-local/caja-local.ps1.
const URL_CAJA_LOCAL = "http://127.0.0.1:8787/abrir";

patch(HardwareProxy.prototype, {
    async openCashbox(action = false) {
        if (!this.pos.config.caja_local) {
            return super.openCashbox(...arguments);
        }
        try {
            const respuesta = await fetch(URL_CAJA_LOCAL, {
                method: "POST",
                targetAddressSpace: "loopback",
                signal: AbortSignal.timeout(5000),
            });
            const { ok, error } = await respuesta.json();
            if (!ok) {
                throw new Error(error);
            }
            if (action) {
                this.pos.logEmployeeMessage(action, "CASH_DRAWER_ACTION");
            }
        } catch (error) {
            // La venta sigue su curso: el dinero se puede guardar abriendo con la llave.
            console.warn("caja-local:", error);
            this.pos.notification.add(
                _t("No se pudo abrir la caja de dinero. Revise que el programa caja-local esté abierto y la impresora encendida."),
                { type: "danger" }
            );
        }
    },
});
