import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { PartnerList } from "@point_of_sale/app/screens/partner_list/partner_list";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { SaldoClientePopup } from "./saldo_cliente";
import { AbonoClientePopup } from "./abono_popup";

patch(PosStore.prototype, {
    get metodoCuentaCliente() {
        return this.config.payment_method_ids.find((pm) => pm.type === "pay_later");
    },

    get puedeRecibirAbonos() {
        return Boolean(this.metodoCuentaCliente) && this.getCashier()?._role !== "minimal";
    },

    avisoAbono(body) {
        this.dialog.add(AlertDialog, { title: _t("Abono de cliente"), body });
    },

    async consultarSaldoCliente() {
        const partner = await makeAwaitable(this.dialog, PartnerList, { partner: null });
        if (!partner) {
            return;
        }
        let cuenta, movimientos;
        try {
            [cuenta, movimientos] = await Promise.all([
                this.data.call("pos.order", "cuenta_cliente_pos", [partner.id]),
                this.data.call("pos.order", "movimientos_cliente_pos", [partner.id]),
            ]);
        } catch {
            return this.avisoAbono(
                _t("Sin conexión: hace falta internet para ver el saldo del cliente.")
            );
        }
        this.dialog.add(SaldoClientePopup, {
            partner,
            saldo: cuenta.saldo,
            deudas: cuenta.deudas,
            movimientos,
        });
    },

    async registrarAbono() {
        const metodo = this.metodoCuentaCliente;
        if (!metodo) {
            return this.avisoAbono(_t("Esta caja no tiene el método de pago Cuenta de cliente."));
        }
        const partner = await makeAwaitable(this.dialog, PartnerList, { partner: null });
        if (!partner) {
            return;
        }
        let cuenta, movimientos;
        try {
            [cuenta, movimientos] = await Promise.all([
                this.data.call("pos.order", "cuenta_cliente_pos", [partner.id]),
                this.data.call("pos.order", "movimientos_cliente_pos", [partner.id]),
            ]);
        } catch {
            return this.avisoAbono(
                _t("Sin conexión: hace falta internet para ver el saldo del cliente.")
            );
        }
        const abono = await makeAwaitable(this.dialog, AbonoClientePopup, {
            partner,
            cuenta,
            movimientos,
        });
        if (!abono) {
            return;
        }
        const monto = abono.monto;

        const order = this.addNewOrder({ partner_id: partner });
        order.es_abono = true;
        order.abono_seleccion = JSON.stringify(abono.seleccion);
        this.setOrder(order);
        const result = order.addPaymentline(metodo);
        if (!result.status) {
            return this.avisoAbono(result.data);
        }
        // Cuenta de cliente en negativo baja la deuda o deja saldo a favor; el monto se cobra con otro medio de pago
        result.data.setAmount(-monto);
        order.selectPaymentline(undefined);
        this.navigate("PaymentScreen", { orderUuid: order.uuid });
    },
});
