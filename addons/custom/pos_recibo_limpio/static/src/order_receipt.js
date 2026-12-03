import { patch } from "@web/core/utils/patch";
import { OrderReceipt } from "@point_of_sale/app/screens/receipt_screen/receipt/order_receipt";

patch(OrderReceipt.prototype, {
    /** Dirección de la empresa: calle, detalle, ciudad y provincia (nombre completo). */
    get direccionLocal() {
        const company = this.order.company;
        return [company.street, company.street2, company.city, company.state_id?.name]
            .filter((parte) => parte)
            .join(", ");
    },
});
