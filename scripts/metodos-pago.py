# Ejecutar con: odoo shell -d <base> --no-http < metodos-pago.py
# Crea los métodos de pago "SINPE Móvil" y "Transferencia bancaria" en las
# empresas que ya tienen caja y los agrega a sus cajas (ejecutarlo de nuevo al
# crear la primera caja de una empresa). El número y el titular se ponen después
# en Punto de venta -> Configuración -> Métodos de pago. Volver a ejecutarlo no
# duplica nada ni toca los métodos que ya existan.
Method = env["pos.payment.method"].sudo().with_context(active_test=False, lang="es_419")

for company in env["res.company"].sudo().search([]):
    configs = env["pos.config"].sudo().search([("company_id", "=", company.id)])
    if not configs:
        print(company.name, ": sin cajas, se omite")
        continue
    existentes = Method.search([("company_id", "=", company.id)])
    # Igual que el método Tarjeta que Odoo crea con la caja
    banco = existentes.filtered(lambda m: m.type == "bank")[:1]
    journal = banco.journal_id or env["account.journal"].sudo().search(
        [("type", "=", "bank"), ("company_id", "=", company.id)], limit=1
    )
    chart = env["account.chart.template"].with_context(allowed_company_ids=company.ids)
    cuenta = banco.outstanding_account_id or chart.ref(
        "account_journal_payment_debit_account_id", raise_if_not_found=False
    ) or company.transfer_account_id
    for name in ("SINPE Móvil", "Transferencia bancaria"):
        if existentes.filtered(lambda m: m.name == name):
            print(company.name, ":", name, "ya existe")
            continue
        Method.with_company(company).create({
            "name": name,
            "company_id": company.id,
            "journal_id": journal.id,
            "outstanding_account_id": cuenta.id,
            "config_ids": [(6, 0, configs.ids)],
        })
        print(company.name, ":", name, "creado en", configs.mapped("name"))
env.cr.commit()
