import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";

// Teclado de pago sin +10 / +20 / +50 ni +/-: 1-9 y abajo coma, 0 y borrar (3 columnas)
const QUITAR = new Set(["+10", "+20", "+50", "-"]);

patch(PaymentScreen.prototype, {
    getNumpadButtons() {
        const botones = super.getNumpadButtons().filter((b) => !QUITAR.has(b.value));
        const borrar = botones.filter((b) => b.value === "Backspace");
        const cero = botones.filter((b) => b.value === "0");
        const resto = botones.filter((b) => b.value !== "Backspace" && b.value !== "0");
        // resto = 1..9 y el separador decimal (último)
        const decimal = resto.pop();
        return [...resto, decimal, ...cero, ...borrar];
    },
});
