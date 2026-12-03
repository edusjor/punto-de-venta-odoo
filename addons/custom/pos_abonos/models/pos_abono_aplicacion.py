from odoo import fields, models


class PosAbonoAplicacion(models.Model):
    """Parte de un abono que el cliente eligió aplicar a un ticket fiado o a un cargo."""

    _name = "pos.abono.aplicacion"
    _description = "Ticket pagado con un abono"
    _order = "id"

    abono_id = fields.Many2one("pos.order", "Abono", required=True, ondelete="cascade", index=True)
    # "orden:<id de pos.order>" o "linea:<id de account.move.line>"
    clave = fields.Char(required=True, index=True)
    referencia = fields.Char("Ticket")
    monto = fields.Float("Monto", required=True)
