from odoo import models


class PosSession(models.Model):
    _inherit = "pos.session"

    def _reconcile_account_move_lines(self, data):
        data = super()._reconcile_account_move_lines(data)
        self._conciliar_abonos()
        return data

    def _conciliar_abonos(self):
        """Aplica el dinero a favor a las facturas o fiados pendientes de los clientes de la sesión."""
        AccountMoveLine = self.env["account.move.line"]
        for session in self.filtered("move_id"):
            pagos = session.order_ids.payment_ids.filtered(
                lambda p: p.payment_method_id.type == "pay_later"
            )
            for partner in pagos.pos_order_id.partner_id:
                accounting = self.env["res.partner"]._find_accounting_partner(partner)
                account = accounting.with_company(session.company_id).property_account_receivable_id
                if not account.reconcile:
                    continue
                domain = [
                    ("account_id", "=", account.id),
                    ("partner_id", "=", accounting.id),
                    ("company_id", "=", session.company_id.id),
                    ("parent_state", "=", "posted"),
                    ("reconciled", "=", False),
                ]
                creditos = AccountMoveLine.search(domain + [("amount_residual", "<", 0)])
                debitos = AccountMoveLine.search(
                    domain + [("amount_residual", ">", 0)], order="date, id"
                )
                if creditos and debitos:
                    (creditos | debitos).reconcile()
