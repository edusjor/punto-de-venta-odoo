import { _t } from "@web/core/l10n/translation";
import { Component, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { parseFloat } from "@web/views/fields/parsers";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { textoSaldo } from "./saldo_cliente";

/**
 * Saldo y abonos del cliente: saldo, lo que debe ticket por ticket y los últimos
 * movimientos; deja pagar todo, solo los tickets marcados o un monto libre.
 * Devuelve {monto, seleccion}; si solo se consulta, se cierra sin nada.
 */
export class AbonoClientePopup extends Component {
    static template = "pos_abonos.AbonoClientePopup";
    static components = { Dialog };
    static props = ["partner", "cuenta", "movimientos?", "getPayload", "close"];

    setup() {
        this.pos = usePos();
        this.state = useState({ marcados: [], monto: "", error: "", verMovimientos: true });
    }

    get deudas() {
        return this.props.cuenta.deudas;
    }

    get movimientos() {
        return this.props.movimientos || [];
    }

    formatoMovimiento(monto) {
        const texto = this.env.utils.formatCurrency(Math.abs(monto));
        return monto > 0 ? `+${texto}` : `-${texto}`;
    }

    get textoSaldo() {
        return textoSaldo(this.pos, this.props.cuenta.saldo);
    }

    formato(monto) {
        return this.env.utils.formatCurrency(monto);
    }

    estaMarcado(clave) {
        return this.state.marcados.includes(clave);
    }

    /** Monto en el campo, como número (0 si no es válido). */
    get montoNumero() {
        try {
            return this.pos.currency.round(parseFloat(this.state.monto || "0"));
        } catch {
            return 0;
        }
    }

    _ponerMontoMarcados() {
        const total = this.deudas
            .filter((d) => this.estaMarcado(d.clave))
            .reduce((suma, d) => suma + d.pendiente, 0);
        this.state.monto = total ? String(this.pos.currency.round(total)) : "";
        this.state.error = "";
    }

    alternar(clave) {
        if (this.estaMarcado(clave)) {
            this.state.marcados = this.state.marcados.filter((c) => c !== clave);
        } else {
            this.state.marcados = [...this.state.marcados, clave];
        }
        this._ponerMontoMarcados();
    }

    pagarTodo() {
        this.state.marcados = this.deudas.map((d) => d.clave);
        this._ponerMontoMarcados();
    }

    /** Cómo queda el cliente si entrega el monto escrito. */
    get textoDespues() {
        return textoSaldo(this.pos, this.props.cuenta.saldo - this.montoNumero);
    }

    confirmar() {
        const monto = this.montoNumero;
        if (!(monto > 0)) {
            this.state.error = _t("Marque tickets o escriba un monto mayor que cero.");
            return;
        }
        // El monto se aplica a los tickets marcados, del más viejo al más nuevo;
        // lo que sobre lo aplica el sistema a lo más viejo (o queda a favor).
        let resto = monto;
        const seleccion = [];
        for (const deuda of this.deudas) {
            if (!this.estaMarcado(deuda.clave) || resto <= 0) {
                continue;
            }
            const aplicado = this.pos.currency.round(Math.min(resto, deuda.pendiente));
            seleccion.push({ clave: deuda.clave, ref: deuda.ref, monto: aplicado });
            resto = this.pos.currency.round(resto - aplicado);
        }
        this.props.getPayload({ monto, seleccion });
        this.props.close();
    }
}
