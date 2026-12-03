import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { UsbPrinter } from "./usb_printer";

patch(PosStore.prototype, {
    async afterProcessServerData() {
        const resultado = await super.afterProcessServerData(...arguments);
        if (this.config.impresora_usb) {
            const impresora = new UsbPrinter();
            this.hardwareProxy.printer = impresora;
            // Sin ventana: solo se reconecta si esta tablet ya la autorizó.
            impresora.conectar().catch((error) => console.warn("impresora-usb:", error));
        }
        return resultado;
    },
});
