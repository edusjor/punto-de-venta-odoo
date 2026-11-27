import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { TextInputPopup } from "@point_of_sale/app/components/popups/text_input_popup/text_input_popup";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { logPosMessage } from "@point_of_sale/app/utils/pretty_console_log";
import { MotivoPopup } from "./motivo_popup";

// Niveles de pos_hr que deben justificar una anulación ("cashier" = Permisos básicos)
const ROLES_CON_MOTIVO = ["minimal", "cashier"];

// Opciones rápidas al quitar productos o cancelar una orden
const opcionesAnulacion = () => [
    _t("El cliente no quiso el plato"),
    _t("Equivocación del cajero"),
    _t("Cambio de opinión"),
];

patch(PosStore.prototype, {
    requiresVoidReason() {
        return Boolean(
            this.config.module_pos_hr && ROLES_CON_MOTIVO.includes(this.getCashier()?._role)
        );
    },

    /**
     * Pide el motivo. Devuelve el texto, o "" si se canceló o se dejó vacío.
     */
    async askVoidReason(title, { placeholder, emptyBody, options = opcionesAnulacion() } = {}) {
        const payload = options?.length
            ? await makeAwaitable(this.dialog, MotivoPopup, {
                  title,
                  options,
                  placeholder: placeholder || _t("Escriba el motivo"),
              })
            : await makeAwaitable(this.dialog, TextInputPopup, {
                  title,
                  placeholder:
                      placeholder || _t("Ej.: me equivoqué de plato, el cliente cambió el pedido"),
                  rows: 2,
              });
        if (payload === undefined) {
            return ""; // ventana cerrada: no se hace nada
        }
        const reason = payload.trim();
        if (!reason) {
            this.dialog.add(AlertDialog, {
                title: _t("Falta el motivo"),
                body:
                    emptyBody ||
                    _t("No se quitó nada: para anular un producto hay que escribir el motivo."),
            });
        }
        return reason;
    },

    /** Agrega una nota interna (etiqueta roja) al pedido. */
    addOrderNote(order, text) {
        let notes = [];
        try {
            notes = JSON.parse(order.internal_note || "[]");
        } catch {
            notes = order.internal_note ? [{ text: order.internal_note, colorIndex: 0 }] : [];
        }
        notes.push({ text, colorIndex: 1 });
        order.setInternalNote(JSON.stringify(notes));
    },

    isLineSentToKitchen(order, line) {
        const sentLines = order.last_order_preparation_change?.lines || {};
        return Object.keys(sentLines).some((key) => key.startsWith(line.uuid));
    },

    /**
     * Deja el motivo como nota interna del pedido y lo registra en el servidor.
     * @param {Array<{line: Object, qty: number}>} items
     */
    async registerVoid(order, items, reason, { wholeOrder = false } = {}) {
        const cashier = this.getCashier();
        const fmtQty = (qty) => this.env.utils.formatProductQty(qty, false);
        const detail = items
            .map(({ line, qty }) => `${fmtQty(qty)} × ${line.getFullProductName()}`)
            .join(", ");

        this.addOrderNote(
            order,
            _t("ANULADO %(detail)s: %(reason)s (%(who)s)", {
                detail,
                reason,
                who: cashier?.name || "",
            })
        );

        const tableName = order.getTable?.()?.getName?.() || order.floatingOrderName || "";
        const lines = items.map(({ line, qty }) => ({
            employee_id: cashier?.model?.name === "hr.employee" ? cashier.id : false,
            order_ref: order.pos_reference || order.name || "",
            table_name: tableName,
            product_id: line.product_id?.id,
            qty,
            price_unit: line.displayPriceUnit,
            amount: line.displayPriceUnit * qty,
            sent_to_kitchen: this.isLineSentToKitchen(order, line),
            whole_order: wholeOrder,
            reason,
        }));
        try {
            await this.data.call("pos.line.void", "register_from_pos", [this.config.id, lines]);
        } catch (error) {
            // Sin conexión: el motivo queda igual en la nota del pedido
            logPosMessage("PosStore", "registerVoid", "No se pudo registrar la anulación", false, [
                error,
            ]);
        }
    },

    async beforeDeleteOrder(order) {
        const canDelete = await super.beforeDeleteOrder(...arguments);
        const lines = order.getOrderlines().filter((line) => !line.combo_parent_id);
        // Borrar una devolución sin cobrar no anula ninguna venta
        if (!canDelete || !lines.length || order.is_refund || !this.requiresVoidReason()) {
            return canDelete;
        }
        const reason = await this.askVoidReason(_t("Motivo para cancelar el pedido"));
        if (!reason) {
            return false;
        }
        await this.registerVoid(
            order,
            lines.map((line) => ({ line, qty: line.getQuantity() })),
            reason,
            { wholeOrder: true }
        );
        return true;
    },
});
