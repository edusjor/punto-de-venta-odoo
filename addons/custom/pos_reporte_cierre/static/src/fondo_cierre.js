import { patch } from "@web/core/utils/patch";
import { parseFloat } from "@web/views/fields/parsers";
import { ClosePosPopup } from "@point_of_sale/app/components/popups/closing_popup/closing_popup";

/**
 * Cierre de caja: "Fondo que deja en caja".
 * Viene con el fondo sugerido de la caja (se puede cambiar). Al cerrar, lo contado menos
 * el fondo se registra como "Retiro de ventas" y la siguiente apertura sugiere el fondo.
 */
patch(ClosePosPopup.prototype, {
    getInitialState() {
        const estado = super.getInitialState(...arguments);
        if (this.pos.config.cash_control) {
            estado.fondo = this.env.utils.formatCurrency(
                this.pos.config.fondo_caja_sugerido || 0,
                false
            );
        }
        return estado;
    },
    get contadoEfectivo() {
        const contado = this.state.payments[this.props.default_cash_details.id]?.counted;
        return this.env.utils.isValidFloat(contado) ? parseFloat(contado) : 0;
    },
    get fondoDeja() {
        return this.env.utils.isValidFloat(this.state.fondo) ? parseFloat(this.state.fondo) : NaN;
    },
    get fondoValido() {
        return !isNaN(this.fondoDeja) && this.fondoDeja >= 0;
    },
    get fondoExcede() {
        return this.fondoValido && this.fondoDeja > this.contadoEfectivo;
    },
    get retiroVentas() {
        return this.fondoValido ? Math.max(this.contadoEfectivo - this.fondoDeja, 0) : 0;
    },
    canConfirm() {
        const puede = super.canConfirm(...arguments);
        if (!this.pos.config.cash_control) {
            return puede;
        }
        return puede && this.fondoValido && !this.fondoExcede;
    },
    async closeSession() {
        if (this.pos.config.cash_control && this.fondoValido) {
            await this.pos.data.call("pos.session", "fijar_fondo_cierre", [
                this.pos.session.id,
                this.fondoDeja,
            ]);
        }
        return super.closeSession(...arguments);
    },
});
