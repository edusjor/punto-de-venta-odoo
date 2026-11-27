import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/services/pos_store";

patch(PosStore.prototype, {
    async _askForPreparation() {
        // Sin impresora de cocina no hay a dónde enviar el pedido
        if (!this.config.preparationCategories.size) {
            return;
        }
        return super._askForPreparation(...arguments);
    },
});
