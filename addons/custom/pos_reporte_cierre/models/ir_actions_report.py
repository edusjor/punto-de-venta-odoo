from odoo import models

REPORTE = "pos_reporte_cierre.reporte_cierre_pdf"


class IrActionsReport(models.Model):
    _inherit = "ir.actions.report"

    def _render_qweb_pdf(self, report_ref, res_ids=None, data=None):
        # El PDF del cierre es un ticket: la hoja mide lo que mide el contenido,
        # sin espacio en blanco al final.
        report = self._get_report(report_ref)
        ids = [res_ids] if isinstance(res_ids, int) else list(res_ids or [])
        if report.report_name == REPORTE and len(ids) == 1:
            alto = self.env["pos.session"].browse(ids)._alto_reporte_cierre_mm()
            self = self.with_context(alto_ticket_mm=alto)
        return super()._render_qweb_pdf(report_ref, res_ids=res_ids, data=data)

    def _build_wkhtmltopdf_args(self, paperformat_id, landscape, specific_paperformat_args=None,
                                set_viewport_size=False):
        args = super()._build_wkhtmltopdf_args(
            paperformat_id, landscape, specific_paperformat_args=specific_paperformat_args,
            set_viewport_size=set_viewport_size)
        alto = self.env.context.get("alto_ticket_mm")
        if alto and "--page-height" in args:
            args[args.index("--page-height") + 1] = f"{alto}mm"
        return args
