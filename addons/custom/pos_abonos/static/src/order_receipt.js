import { patch } from "@web/core/utils/patch";
import { OrderReceipt } from "@point_of_sale/app/screens/receipt_screen/receipt/order_receipt";

patch(OrderReceipt.prototype, {
    /** Pagos que se imprimen: en un abono, solo el medio por el que entró el dinero. */
    get pagosRecibo() {
        if (!this.order.es_abono) {
            return this.paymentLines;
        }
        return this.paymentLines.filter((line) => line.payment_method_id.type !== "pay_later");
    },
    /** Abono: tickets que el cliente eligió pagar (ref y monto). */
    get ticketsAbonados() {
        try {
            return JSON.parse(this.order.abono_seleccion || "[]");
        } catch {
            return [];
        }
    },
    get montoAbono() {
        return this.pagosRecibo.reduce((total, line) => total + line.getAmount(), 0);
    },
    /** "Debe ₡X", "A favor ₡X" o "Sin saldo", con el saldo guardado al cobrar. */
    get textoSaldoRecibo() {
        const saldo = this.order.saldo_cliente_recibo || 0;
        if (this.order.currency.isZero(saldo)) {
            return "Sin saldo";
        }
        const monto = this.formatCurrency(Math.abs(saldo));
        return saldo > 0 ? `Debe ${monto}` : `A favor ${monto}`;
    },
});
