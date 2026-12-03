// Conversión a órdenes ESC/POS. Sin dependencias de Odoo.

// Papel de 80 mm a 203 ppp.
export const ANCHO_PAPEL = 576;
// Debajo de este brillo (0-255) el punto se imprime negro. Más alto = letra más gruesa.
const UMBRAL = 170;
// Algunas impresoras no aguantan una imagen enorme de una vez: se envía por bandas.
const FILAS_POR_BANDA = 256;

const INICIAR = [0x1b, 0x40];
// Un salto de línea y corte (GS V 66 0): la impresora avanza sola hasta la cuchilla.
const AVANZAR_Y_CORTAR = [0x0a, 0x1d, 0x56, 0x42, 0x00];

// ESC p m t1 t2: m 0 = pin 2 (el que abre esta caja), pulso de 50 ms y pausa de 500 ms.
export const ABRIR_CAJA = new Uint8Array([0x1b, 0x70, 0, 25, 250]);

/**
 * Convierte píxeles RGBA en un recibo ESC/POS (GS v 0) centrado en el papel.
 * @param {Uint8ClampedArray} pixeles
 * @param {number} ancho
 * @param {number} alto
 * @returns {Uint8Array}
 */
export function imagenAEscPos(pixeles, ancho, alto, anchoPapel = ANCHO_PAPEL) {
    const porFila = Math.ceil(anchoPapel / 8);
    const visible = Math.min(ancho, anchoPapel);
    const margen = Math.floor((anchoPapel - visible) / 2);
    const bandas = Math.ceil(alto / FILAS_POR_BANDA);
    const salida = new Uint8Array(
        INICIAR.length + bandas * 8 + porFila * alto + AVANZAR_Y_CORTAR.length
    );
    salida.set(INICIAR, 0);
    let pos = INICIAR.length;
    for (let inicio = 0; inicio < alto; inicio += FILAS_POR_BANDA) {
        const filas = Math.min(FILAS_POR_BANDA, alto - inicio);
        salida.set(
            [0x1d, 0x76, 0x30, 0, porFila & 255, porFila >> 8, filas & 255, filas >> 8],
            pos
        );
        pos += 8;
        for (let y = inicio; y < inicio + filas; y++) {
            for (let x = 0; x < visible; x++) {
                const i = (y * ancho + x) * 4;
                const brillo =
                    (pixeles[i] * 299 + pixeles[i + 1] * 587 + pixeles[i + 2] * 114) / 1000;
                if (pixeles[i + 3] >= 128 && brillo < UMBRAL) {
                    const punto = x + margen;
                    salida[pos + (punto >> 3)] |= 0x80 >> (punto & 7);
                }
            }
            pos += porFila;
        }
    }
    salida.set(AVANZAR_Y_CORTAR, pos);
    return salida;
}
