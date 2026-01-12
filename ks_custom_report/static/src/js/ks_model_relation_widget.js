/** @odoo-module **/

import { registry } from "@web/core/registry";
import { ModelFieldSelector } from "@web/core/model_field_selector/model_field_selector";
import { Component } from "@odoo/owl";

export class KsQueryBuilder extends Component {
    static template = "ks_model_relations.KsQueryBuilder";
    static components = { ModelFieldSelector };

    setup() {
        // Setup hook for any initialization
    }

    async onFieldChange(fieldName) {
        const changes = fieldName;
        this.props.record.update({ [this.props.name]: changes });
    }
}

export const KsQueryBuilderField = {
    component: KsQueryBuilder,
};

registry.category("fields").add("ks_model_relations", KsQueryBuilderField);

