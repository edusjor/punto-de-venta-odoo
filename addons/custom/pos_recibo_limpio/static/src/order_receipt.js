import { patch } from "@web/core/utils/patch";
import { OrderReceipt } from "@point_of_sale/app/screens/receipt_screen/receipt/order_receipt";

patch(OrderReceipt.prototype, {
    /** Calle, ciudad, provincia y código postal, separados por comas y sin vacíos. */
    get direccionEmpresa() {
        const company = this.order.company;
        return [company.street, company.city, company.state_id?.code, company.zip]
            .filter((parte) => parte)
            .join(", ");
    },
});
