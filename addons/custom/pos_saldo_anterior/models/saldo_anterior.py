from odoo import Command, api, fields, models
from odoo.exceptions import UserError


class PosSaldoAnterior(models.TransientModel):
    _name = "pos.saldo.anterior"
    _description = "Saldo anterior del cliente"

    partner_id = fields.Many2one("res.partner", "Cliente", required=True, readonly=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company)
    currency_id = fields.Many2one(related="company_id.currency_id")
    tipo = fields.Selection(
        [("debe", "Debe (se le fió)"), ("favor", "A favor (dejó dinero)")],
        "El cliente", required=True, default="debe",
    )
    monto = fields.Monetary("Monto", required=True)
    nota = fields.Char("Nota", help="Por ejemplo: cuaderno de noviembre")
    fecha = fields.Date("Fecha", required=True, default=fields.Date.context_today)
    saldo_actual = fields.Char("Saldo actual", compute="_compute_saldo_actual")

    def _saldo(self, partner):
        """Positivo si debe, negativo si tiene a favor (igual que en la caja)."""
        pos_order = self.env["pos.order"]
        if hasattr(pos_order, "saldo_cliente_pos"):
            return pos_order.with_company(self.company_id).saldo_cliente_pos(partner.id)
        cuenta = self.env["res.partner"]._find_accounting_partner(partner)
        return cuenta.sudo().with_company(self.company_id).credit

    def _texto(self, saldo):
        if self.currency_id.is_zero(saldo):
            return self.env._("Sin saldo")
        monto = self.currency_id.format(abs(saldo))
        if saldo > 0:
            return self.env._("Debe %s", monto)
        return self.env._("A favor %s", monto)

    @api.depends("partner_id", "company_id")
    def _compute_saldo_actual(self):
        for wizard in self:
            wizard.saldo_actual = wizard._texto(wizard._saldo(wizard.partner_id)) if wizard.partner_id else ""

    def action_registrar(self):
        self.ensure_one()
        if self.monto <= 0:
            raise UserError(self.env._("Escriba un monto mayor que cero."))
        company = self.company_id
        cliente = self.env["res.partner"]._find_accounting_partner(self.partner_id)
        cuenta_cliente = cliente.with_company(company).property_account_receivable_id
        contrapartida = company.sudo().get_unaffected_earnings_account()
        diario = self.env["account.journal"].sudo().search(
            [("type", "=", "general"), ("company_id", "=", company.id)], limit=1)
        if not (cuenta_cliente and contrapartida and diario):
            raise UserError(self.env._(
                "Falta configurar la contabilidad de la empresa (cuentas o diario de operaciones varias)."))

        debe = self.tipo == "debe"
        texto = self.env._("Saldo anterior: debe") if debe else self.env._("Saldo anterior: a favor")
        if self.nota:
            texto = f"{texto} ({self.nota})"
        asiento = self.env["account.move"].sudo().with_company(company).create({
            "move_type": "entry",
            "journal_id": diario.id,
            "date": self.fecha,
            "ref": texto,
            "line_ids": [
                Command.create({
                    "account_id": cuenta_cliente.id, "partner_id": cliente.id, "name": texto,
                    "debit": self.monto if debe else 0.0, "credit": 0.0 if debe else self.monto,
                }),
                Command.create({
                    "account_id": contrapartida.id, "partner_id": cliente.id, "name": texto,
                    "debit": 0.0 if debe else self.monto, "credit": self.monto if debe else 0.0,
                }),
            ],
        })
        asiento.action_post()
        nuevo = self._texto(self._saldo(self.partner_id))
        self.partner_id.sudo().message_post(body=self.env._(
            "%(texto)s: %(monto)s, registrado por %(usuario)s. Saldo ahora: %(nuevo)s.",
            texto=texto, monto=self.currency_id.format(self.monto),
            usuario=self.env.user.name, nuevo=nuevo,
        ))
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": self.env._("Saldo anterior registrado"),
                "message": f"{self.partner_id.name}: {nuevo}",
                "type": "success",
                "next": {"type": "ir.actions.act_window_close"},
            },
        }
