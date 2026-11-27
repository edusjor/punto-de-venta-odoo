import { Component, onMounted, useRef, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";

/**
 * Motivo con opciones rápidas: con una opción elegida la nota es opcional;
 * sin opción, la nota es obligatoria.
 */
export class MotivoPopup extends Component {
    static template = "pos_motivo_anulacion.MotivoPopup";
    static components = { Dialog };
    static props = {
        title: String,
        options: { type: Array, element: String },
        placeholder: { type: String, optional: true },
        getPayload: Function,
        close: Function,
    };

    setup() {
        this.state = useState({ option: null, note: "" });
        this.noteRef = useRef("note");
        onMounted(() => this.noteRef.el?.focus());
    }

    get canApply() {
        return Boolean(this.state.option || this.state.note.trim());
    }

    toggleOption(option) {
        this.state.option = this.state.option === option ? null : option;
    }

    confirm() {
        if (!this.canApply) {
            return;
        }
        const note = this.state.note.trim();
        const reason = [this.state.option, note].filter(Boolean).join(": ");
        this.props.getPayload(reason);
        this.props.close();
    }
}
