import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { TextInputPopup } from "@point_of_sale/app/components/popups/text_input_popup/text_input_popup";
import { PosOrder } from "@point_of_sale/app/models/pos_order";
import { ReceiptHeader } from "@point_of_sale/app/screens/receipt_screen/receipt/receipt_header/receipt_header";
import { TicketScreen } from "@point_of_sale/app/screens/ticket_screen/ticket_screen";
import { RestaurantTable } from "@pos_restaurant/app/models/restaurant_table";
import { FloorScreen } from "@pos_restaurant/app/screens/floor_screen/floor_screen";

patch(RestaurantTable.prototype, {
    getName() {
        return this.name || super.getName(...arguments);
    },
});

patch(PosOrder.prototype, {
    getName() {
        const name = super.getName(...arguments);
        // pos_restaurant devuelve "T <número> & <número>..." para pedidos de mesa
        const table = this.config.module_pos_restaurant && this.getTable();
        if (!table || typeof name !== "string" || !name.startsWith("T ")) {
            return name;
        }
        const childTables = this.models["restaurant.table"].filter(
            (t) => t.floor_id && t.floor_id.id === table.floor_id?.id && table.isParent(t)
        );
        return "T " + [table, ...childTables].map((t) => t.getName()).join(" & ");
    },
});

patch(ReceiptHeader.prototype, {
    get tableName() {
        const table = this.order.table_id || this.order.self_ordering_table_id;
        if (table && this.order.customer_count) {
            return _t("Table %(number)s, Guests: %(count)s", {
                number: table.getName(),
                count: this.order.customer_count,
            });
        }
        if (table) {
            return _t("Table %(number)s", { number: table.getName() });
        }
        return "";
    },
});

patch(TicketScreen.prototype, {
    getTableTag(order) {
        return order.table_id?.getName();
    },
});

patch(FloorScreen.prototype, {
    async renameTable() {
        if (this.selectedTables.length !== 1) {
            return super.renameTable(...arguments);
        }
        const table = this.selectedTables[0];
        this.dialog.add(TextInputPopup, {
            startingValue: table.getName(),
            title: _t("Nombre o número de la mesa"),
            placeholder: _t("Ej.: 5, Barra 2, VIP"),
            getPayload: (value) => {
                const newValue = (value || "").trim();
                if (!newValue || newValue === table.getName()) {
                    return;
                }
                const vals = /^\d+$/.test(newValue)
                    ? { table_number: parseInt(newValue), name: false }
                    : { name: newValue };
                this.pos.data.write("restaurant.table", [table.id], vals);
            },
        });
    },
});
