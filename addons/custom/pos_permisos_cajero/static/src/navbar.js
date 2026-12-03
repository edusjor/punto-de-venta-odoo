import { patch } from "@web/core/utils/patch";
import { Navbar } from "@point_of_sale/app/components/navbar/navbar";

patch(Navbar.prototype, {
    get showCloseSession() {
        // "cashier" = Permisos básicos en pos_hr
        return super.showCloseSession || this.pos.getCashier()?._role === "cashier";
    },
    get showEditPlanButton() {
        return (
            super.showEditPlanButton ||
            (this.pos.config.module_pos_restaurant && this.pos.getCashier()?._role === "cashier")
        );
    },
});
