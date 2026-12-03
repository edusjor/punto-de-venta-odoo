import { patch } from "@web/core/utils/patch";
import { ListRenderer } from "@web/views/list/list_renderer";

/**
 * Inventario físico (inventario simple): Enter guarda la línea y sale de la edición,
 * sin pasar al producto siguiente. Así no se escribe por error en otra línea.
 */
patch(ListRenderer.prototype, {
    editNextRecord(record, group) {
        const list = this.props.list;
        if (list.resModel === "stock.quant" && list.context?.inventario_simple_aplicar) {
            list.leaveEditMode({ validate: true });
            return;
        }
        return super.editNextRecord(...arguments);
    },
});
