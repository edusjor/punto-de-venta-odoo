import { patch } from "@web/core/utils/patch";
import { PartnerList } from "@point_of_sale/app/screens/partner_list/partner_list";

patch(PartnerList.prototype, {
    // Usuarios, empleados y empresas propias no son clientes
    getPartners(partners) {
        return super.getPartners(partners.filter((partner) => !partner.pos_es_interno));
    },
});
