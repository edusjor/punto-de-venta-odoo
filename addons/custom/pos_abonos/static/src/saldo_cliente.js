import { _t } from "@web/core/l10n/translation";
import { Component, useEffect, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { patch } from "@web/core/utils/patch";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { PaymentScreenPaymentLines } from "@point_of_sale/app/screens/payment_screen/payment_lines/payment_lines";

/** Texto del saldo: positivo si debe, negativo si tiene dinero a favor. */
export function textoSaldo(pos, saldo) {
    if (pos.currency.isZero(saldo)) {
        return _t("Sin saldo");
    }
    const monto = pos.env.utils.formatCurrency(Math.abs(saldo));
    return saldo > 0 ? _t("Debe %s", monto) : _t("A favor %s", monto);
}

/** Ventana con el saldo y los últimos movimientos del cliente. */
export class SaldoClientePopup extends Component {
    static template = "pos_abonos.SaldoClientePopup";
    static components = { Dialog };
    static props = ["partner", "saldo", "deudas?", "movimientos", "close"];

    setup() {
        this.pos = usePos();
    }

    get textoSaldo() {
        return textoSaldo(this.pos, this.props.saldo);
    }

    get deudas() {
        return this.props.deudas || [];
    }

    formato(monto) {
        return this.env.utils.formatCurrency(monto);
    }

    formatoMonto(monto) {
        const texto = this.env.utils.formatCurrency(Math.abs(monto));
        return monto > 0 ? `+${texto}` : `-${texto}`;
    }
}

/** En la línea de Cuenta de cliente: saldo actual y cómo queda con este cobro. */
export class SaldoClienteLinea extends Component {
    static template = "pos_abonos.SaldoClienteLinea";
    static props = ["partnerId", "amount"];

    setup() {
        this.pos = usePos();
        this.state = useState({ saldo: null });
        useEffect(
            (partnerId) => {
                this.state.saldo = null;
                this.pos.data
                    .call("pos.order", "saldo_cliente_pos", [partnerId])
                    .then((saldo) => {
                        if (partnerId === this.props.partnerId) {
                            this.state.saldo = saldo;
                        }
                    })
                    // Sin conexión no se puede saber el saldo; el cobro sigue igual.
                    .catch(() => {});
            },
            () => [this.props.partnerId]
        );
    }

    get textoActual() {
        return textoSaldo(this.pos, this.state.saldo);
    }

    get textoDespues() {
        return textoSaldo(this.pos, this.state.saldo + this.props.amount);
    }
}

patch(PaymentScreenPaymentLines, {
    components: { ...PaymentScreenPaymentLines.components, SaldoClienteLinea },
});
