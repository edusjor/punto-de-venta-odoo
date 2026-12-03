import { _t } from "@web/core/l10n/translation";
import { BasePrinter } from "@point_of_sale/app/utils/printer/base_printer";
import { ABRIR_CAJA, imagenAEscPos } from "./esc_pos";

const TROZO_USB = 4096;
// 7 es la clase USB de las impresoras.
const CLASE_IMPRESORA = 7;
const INTENTOS_TOMAR = 4;
const ESPERA_TOMAR = 700;

function buscarSalida(dispositivo) {
    const candidatos = [];
    for (const interfaz of dispositivo.configuration?.interfaces || []) {
        for (const alterna of interfaz.alternates) {
            const punto = alterna.endpoints.find((e) => e.direction === "out" && e.type === "bulk");
            if (punto) {
                candidatos.push({ interfaz, alterna, punto });
            }
        }
    }
    return candidatos.find((c) => c.alterna.interfaceClass === CLASE_IMPRESORA) || candidatos[0];
}

/**
 * Impresora de recibos ESC/POS conectada por USB, usando WebUSB desde el navegador.
 */
export class UsbPrinter extends BasePrinter {
    setup() {
        super.setup(...arguments);
        this.dispositivo = null;
        this.salida = null;
        // Evita que una orden de caja se mezcle con los datos de un recibo.
        this.cola = Promise.resolve();
        navigator.usb?.addEventListener("disconnect", ({ device }) => {
            if (device === this.dispositivo) {
                this.dispositivo = null;
            }
        });
        navigator.usb?.addEventListener("connect", () => {
            this.conectar().catch((error) => console.warn("impresora-usb:", error));
        });
        // Solo una pestaña puede tener la impresora. Se suelta al quedar oculta o al recargar,
        // para que una pestaña olvidada en segundo plano no bloquee a la que está en uso.
        window.addEventListener("pagehide", () => this.liberar());
        document.addEventListener("visibilitychange", () => {
            if (document.hidden) {
                this.liberar();
            } else {
                this.conectar().catch((error) => console.warn("impresora-usb:", error));
            }
        });
    }

    liberar() {
        return this.enCola(async () => {
            const dispositivo = this.dispositivo;
            this.dispositivo = null;
            await dispositivo?.close().catch(() => {});
        });
    }

    enCola(tarea) {
        const resultado = this.cola.then(tarea, tarea);
        this.cola = resultado.catch(() => {});
        return resultado;
    }

    /**
     * Conecta con una impresora ya autorizada. La ventana para elegir una nueva solo puede
     * abrirse justo después de que el usuario toque algo (interactivo).
     * @returns {Promise<boolean>} si quedó conectada
     */
    conectar({ interactivo = false } = {}) {
        return this.enCola(async () => {
            if (this.dispositivo?.opened) {
                return true;
            }
            if (!navigator.usb) {
                throw new Error(_t("Este navegador no permite USB directo. Use Chrome con https."));
            }
            const autorizados = await navigator.usb.getDevices();
            let dispositivo = autorizados.find((d) =>
                d.configurations.some((c) =>
                    c.interfaces.some((i) =>
                        i.alternates.some((a) => a.interfaceClass === CLASE_IMPRESORA)
                    )
                )
            ) || autorizados[0];
            if (!dispositivo && interactivo) {
                dispositivo = await navigator.usb.requestDevice({ filters: [] });
            }
            if (!dispositivo) {
                return false;
            }
            await this.abrir(dispositivo);
            return true;
        });
    }

    async abrir(dispositivo) {
        await dispositivo.open();
        if (!dispositivo.configuration) {
            await dispositivo.selectConfiguration(1);
        }
        const encontrada = buscarSalida(dispositivo);
        if (!encontrada) {
            throw new Error(_t("El dispositivo elegido no tiene una salida para imprimir."));
        }
        await this.tomarInterfaz(dispositivo, encontrada.interfaz.interfaceNumber);
        if (encontrada.alterna.alternateSetting !== 0) {
            await dispositivo.selectAlternateInterface(
                encontrada.interfaz.interfaceNumber,
                encontrada.alterna.alternateSetting
            );
        }
        this.dispositivo = dispositivo;
        this.salida = encontrada.punto.endpointNumber;
    }

    /**
     * Tras recargar, la pestaña anterior puede tardar un momento en soltar la impresora.
     */
    async tomarInterfaz(dispositivo, numero) {
        for (let intento = 1; ; intento++) {
            try {
                await dispositivo.claimInterface(numero);
                return;
            } catch (error) {
                if (intento >= INTENTOS_TOMAR) {
                    console.warn("impresora-usb:", error);
                    await dispositivo.close().catch(() => {});
                    throw new Error(
                        _t("La impresora está ocupada por otra pestaña o aplicación.")
                    );
                }
                await new Promise((listo) => setTimeout(listo, ESPERA_TOMAR));
            }
        }
    }

    enviar(datos) {
        return this.enCola(async () => {
            try {
                for (let i = 0; i < datos.length; i += TROZO_USB) {
                    const { status } = await this.dispositivo.transferOut(
                        this.salida,
                        datos.slice(i, i + TROZO_USB)
                    );
                    if (status !== "ok") {
                        throw new Error(`USB: ${status}`);
                    }
                }
            } catch (error) {
                // El siguiente intento vuelve a conectar desde cero.
                this.dispositivo = null;
                throw error;
            }
        });
    }

    /**
     * @override
     * Sin impresora conectada no se genera el recibo: el botón "Reintentar" llega aquí con
     * un toque del usuario y por eso puede abrir la ventana para elegirla.
     */
    async printReceipt(receipt) {
        if (!receipt && !this.receiptQueue.length) {
            return { successful: true };
        }
        let conectada;
        try {
            conectada = await this.conectar({
                interactivo: Boolean(navigator.userActivation?.isActive),
            });
        } catch (error) {
            console.warn("impresora-usb:", error);
            return this.errorImpresora(error.message);
        }
        if (!conectada) {
            return this.errorImpresora(_t("Toque Reintentar y elija la impresora en la lista."));
        }
        return super.printReceipt(receipt);
    }

    /**
     * @override
     */
    processCanvas(canvas) {
        const { data, width, height } = canvas
            .getContext("2d")
            .getImageData(0, 0, canvas.width, canvas.height);
        return imagenAEscPos(data, width, height);
    }

    /**
     * @override
     */
    async sendPrintingJob(datos) {
        await this.enviar(datos);
        return { result: true };
    }

    /**
     * @override
     */
    async openCashbox() {
        const conectada = await this.conectar({
            interactivo: Boolean(navigator.userActivation?.isActive),
        });
        if (!conectada) {
            throw new Error(_t("Impresora USB sin conectar"));
        }
        await this.enviar(ABRIR_CAJA);
    }

    errorImpresora(detalle) {
        return {
            successful: false,
            canRetry: true,
            message: {
                title: _t("No se pudo usar la impresora USB"),
                body:
                    detalle +
                    " " +
                    _t("Revise el cable y que esté encendida, y cierre otras pestañas que la usen."),
            },
        };
    }

    /**
     * @override
     */
    getActionError() {
        return this.errorImpresora(_t("El envío a la impresora falló."));
    }

    /**
     * @override
     */
    getResultsError() {
        return this.errorImpresora(_t("La impresora no aceptó el recibo."));
    }
}
