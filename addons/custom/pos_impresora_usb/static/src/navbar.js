import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { Navbar } from "@point_of_sale/app/components/navbar/navbar";

patch(Navbar.prototype, {
    async conectarImpresoraUsb() {
        const { notification, hardwareProxy } = this.pos;
        try {
            if (await hardwareProxy.printer.conectar({ interactivo: true })) {
                notification.add(_t("Impresora USB conectada."), { type: "success" });
            }
        } catch (error) {
            console.warn("impresora-usb:", error);
            // Cerrar la ventana sin elegir nada no es un error que deba avisarse.
            if (error.name !== "NotFoundError") {
                notification.add(_t("No se pudo conectar: %s", error.message), { type: "danger" });
            }
        }
    },
});
