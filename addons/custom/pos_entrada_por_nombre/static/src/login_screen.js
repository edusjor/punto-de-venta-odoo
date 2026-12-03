/* global Sha1 */

import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { LoginScreen } from "@point_of_sale/app/screens/login_screen/login_screen";
import { NumberPopup } from "@point_of_sale/app/components/popups/number_popup/number_popup";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";

patch(LoginScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.dialog = useService("dialog");
    },

    get employeesToLogin() {
        // Copia: ordenar la lista interna (reactiva) redibuja sin fin
        return [...this.pos.models["hr.employee"].getAll()].sort((a, b) =>
            a.name.localeCompare(b.name)
        );
    },

    async loginEmployee(employee) {
        if (employee._pin) {
            const pin = await makeAwaitable(this.dialog, NumberPopup, {
                title: employee.name,
                subtitle: _t("Escriba su PIN"),
                formatDisplayedValue: (x) => x.replace(/./g, "•"),
            });
            if (!pin) {
                return;
            }
            // Solo vale el PIN de la persona elegida
            if (Sha1.hash(pin) !== employee._pin) {
                this.pos.notification.add(_t("El PIN no corresponde a %s.", employee.name), {
                    type: "warning",
                    title: _t("PIN incorrecto"),
                });
                return;
            }
        }
        if (!this.pos.canLoginCashier(employee)) {
            return;
        }
        // Lo mismo que hace pos_hr al entrar con el PIN
        this.pos.hasLoggedIn = true;
        this.pos.setCashier(employee);
        const selectedScreen = this.pos.defaultPage;
        const props = { ...selectedScreen.params, orderUuid: this.pos.selectedOrderUuid };
        if (selectedScreen.page === "FloorScreen") {
            delete props.orderUuid;
        }
        this.pos.navigate(selectedScreen.page, props);
    },

    /** Cierra la sesión de este aparato (no cierra la caja ni toca las ventas). */
    cerrarSesion() {
        this.dialog.add(ConfirmationDialog, {
            title: _t("Cerrar sesión"),
            body: _t(
                "Se cerrará la sesión en este aparato. La caja y las ventas siguen igual. " +
                    "Para volver a entrar se necesita el usuario y la contraseña."
            ),
            confirmLabel: _t("Cerrar sesión"),
            cancelLabel: _t("Cancelar"),
            confirm: async () => {
                // Antes de salir se envían las ventas pendientes al servidor
                if (await this.pos.pushOrdersWithClosingPopup()) {
                    window.location = "/web/session/logout?redirect=/web/login";
                }
            },
            cancel: () => {},
        });
    },
});
