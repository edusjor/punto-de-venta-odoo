import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { parseFloat } from "@web/views/fields/parsers";
import { OrderSummary } from "@point_of_sale/app/screens/product_screen/order_summary/order_summary";

patch(OrderSummary.prototype, {
    async updateSelectedOrderline({ buffer, key }) {
        const order = this.pos.getOrder();
        let line = order?.getSelectedOrderline();
        if (
            !line ||
            this.pos.numpadMode !== "quantity" ||
            line.isTipLine() ||
            this.pos.disallowLineQuantityChange() ||
            !this.pos.requiresVoidReason()
        ) {
            return super.updateSelectedOrderline(...arguments);
        }
        line = line.combo_parent_id || line;
        const value = buffer === null ? "remove" : buffer;
        let newQty;
        try {
            newQty = value === "remove" || value === "" ? 0 : parseFloat(value);
        } catch {
            return super.updateSelectedOrderline(...arguments);
        }
        const currentQty = line.getQuantity();
        // Solo cuando baja la cantidad (cantidades negativas: comportamiento normal)
        if (!(newQty >= 0 && newQty < currentQty)) {
            return super.updateSelectedOrderline(...arguments);
        }

        this.numberBuffer.reset();
        const reason = await this.pos.askVoidReason(
            _t("Motivo para quitar %(qty)s × %(product)s", {
                qty: this.env.utils.formatProductQty(currentQty - newQty, false),
                product: line.getFullProductName(),
            })
        );
        if (!reason) {
            return;
        }
        await this.pos.registerVoid(order, [{ line, qty: currentQty - newQty }], reason);
        order.selectOrderline(line);
        if (newQty === 0) {
            this._setValue("remove");
            this.pos.numpadMode = "quantity";
        } else {
            this._setValue(String(newQty));
        }
    },
});
