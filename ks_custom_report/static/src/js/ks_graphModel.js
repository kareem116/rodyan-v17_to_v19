/** @odoo-module */

import { GraphModel } from "@web/views/graph/graph_model";
import { useService } from "@web/core/utils/hooks";
import { patch } from "@web/core/utils/patch";
import { user } from "@web/core/user";

patch(GraphModel.prototype, {
    /**
     * @override
     */
    setup(params) {
        this.rpc = useService("rpc");
        this.action = useService("action");
        super.setup(params);


},


        async getKsmodelDomain(domain){
            var context = user.context;
            var result = await this.rpc(
                '/ks_custom_report/get_model_name',
                {
                    model: this.metaData.resModel,
                    local_context: context,
                    domain: domain,
                }
            )
            if(result){
                 this.env.services.action.doAction(result);
            }
        },


});