import { _t } from "@web/core/l10n/translation";
import { Component, onWillStart, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { LoginScreen } from "@point_of_sale/app/screens/login_screen/login_screen";
import { Navbar } from "@point_of_sale/app/components/navbar/navbar";

/** Ticket del reporte de cierre (se ve en pantalla y se imprime igual). */
export class ReporteCierre extends Component {
    static template = "pos_reporte_cierre.ReporteCierre";
    static props = ["datos", "impreso?"];

    get cierre() {
        return this.props.datos.cierre;
    }
    get pagos() {
        const sufijo = " " + this.cierre.nombre;
        return this.props.datos.payments.map((p) => ({
            ...p,
            nombre: p.name.endsWith(sufijo) ? p.name.slice(0, -sufijo.length) : p.name,
        }));
    }
    get efectivo() {
        return this.pagos.find((p) => p.cash);
    }
    get totalDiferencia() {
        return this.pagos.reduce((suma, p) => suma + (p.count ? p.money_difference || 0 : 0), 0);
    }
    get totalCategorias() {
        return this.cierre.categorias.reduce((suma, c) => suma + c.total, 0);
    }
    get unidades() {
        return this.cierre.categorias.reduce((suma, c) => suma + c.unidades, 0);
    }
    monto(valor) {
        return this.env.utils.formatCurrency(valor || 0);
    }
    cantidad(valor) {
        return Number.isInteger(valor) ? String(valor) : valor.toFixed(2);
    }
}

/** Lista de cierres; al elegir uno se ve el reporte y se puede imprimir. */
export class CierresPopup extends Component {
    static template = "pos_reporte_cierre.CierresPopup";
    static components = { Dialog, ReporteCierre };
    static props = ["close"];

    setup() {
        this.pos = usePos();
        this.dialog = useService("dialog");
        this.state = useState({ lista: [], datos: null, cargando: true, imprimiendo: false });
        onWillStart(async () => {
            try {
                this.state.lista = await this.pos.data.call("pos.session", "cierres_pos", [
                    this.pos.config.id,
                ]);
            } catch {
                this.aviso(_t("Sin conexión: hace falta internet para ver los cierres."));
            }
            this.state.cargando = false;
        });
    }

    aviso(body) {
        this.dialog.add(AlertDialog, { title: _t("Reportes de cierre"), body });
    }

    monto(valor) {
        return this.env.utils.formatCurrency(valor || 0);
    }

    async ver(cierre) {
        this.state.cargando = true;
        try {
            this.state.datos = await this.pos.data.call("pos.session", "datos_cierre_pos", [cierre.id]);
        } catch {
            this.aviso(_t("Sin conexión: hace falta internet para ver el cierre."));
        }
        this.state.cargando = false;
    }

    /** Baja el PDF directo (no lo abre en el navegador). */
    async descargar() {
        const { id, nombre } = this.state.datos.cierre;
        this.state.imprimiendo = true;
        try {
            const respuesta = await fetch(`/report/pdf/pos_reporte_cierre.reporte_cierre_pdf/${id}`, {
                credentials: "same-origin",
            });
            if (!respuesta.ok) {
                throw new Error(String(respuesta.status));
            }
            const enlace = document.createElement("a");
            enlace.href = URL.createObjectURL(await respuesta.blob());
            enlace.download = `Cierre ${nombre.replaceAll("/", "-")}.pdf`;
            document.body.appendChild(enlace);
            enlace.click();
            enlace.remove();
            setTimeout(() => URL.revokeObjectURL(enlace.href), 30000);
        } catch {
            this.aviso(_t("No se pudo descargar el reporte. Revise la conexión e intente de nuevo."));
        } finally {
            this.state.imprimiendo = false;
        }
    }

    volver() {
        this.state.datos = null;
    }

    async imprimir() {
        this.state.imprimiendo = true;
        try {
            await this.pos.printer.print(
                ReporteCierre,
                { datos: this.state.datos, impreso: luxon.DateTime.now().toFormat("dd/MM/yyyy hh:mm a") },
                { webPrintFallback: true }
            );
        } finally {
            this.state.imprimiendo = false;
        }
    }
}

function abrirCierres(component) {
    component.env.services.dialog.add(CierresPopup, {});
}

// Pantalla de inicio de la caja (también con la caja cerrada)
patch(LoginScreen.prototype, {
    abrirReportesCierre() {
        abrirCierres(this);
    },
});

// Menú ☰ de la caja
patch(Navbar.prototype, {
    abrirReportesCierre() {
        abrirCierres(this);
    },
});
