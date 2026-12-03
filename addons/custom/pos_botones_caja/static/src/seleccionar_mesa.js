import { Component } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { patch } from "@web/core/utils/patch";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { ProductScreen } from "@point_of_sale/app/screens/product_screen/product_screen";

// Ventana para elegir la mesa tocándola (en lugar de escribir su número).
export class SeleccionarMesaPopup extends Component {
    static template = "pos_botones_caja.SeleccionarMesaPopup";
    static components = { Dialog };
    static props = { getPayload: Function, close: Function };

    setup() {
        this.pos = usePos();
    }
    get pisos() {
        return (this.pos.config.floor_ids || [])
            .map((floor) => ({
                floor,
                mesas: floor.table_ids
                    .filter((mesa) => mesa.active !== false && !mesa.parent_id)
                    .sort((a, b) => a.table_number - b.table_number),
            }))
            .filter((piso) => piso.mesas.length);
    }
    ocupada(mesa) {
        return mesa.getOrders().some((order) => !order.finalized && order.lines.length);
    }
    elegir(mesa) {
        this.props.getPayload(mesa);
        this.props.close();
    }
}

patch(ProductScreen.prototype, {
    // Botón "Mesa" de un pedido sin mesa: misma asignación que Odoo hace al
    // escribir el número (setTableFromUi pasa el pedido a esa mesa).
    async setTable() {
        const mesa = await makeAwaitable(this.dialog, SeleccionarMesaPopup, {});
        if (mesa) {
            await this.pos.setTableFromUi(mesa);
        }
    },
});
