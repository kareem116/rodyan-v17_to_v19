from odoo import models, fields, api, _
from datetime import datetime, date, timedelta
from odoo.exceptions import ValidationError
from dateutil import relativedelta

class HrVersion(models.Model):
    _inherit = 'hr.version'

    @api.onchange('l10n_sa_wage_with_allowances_sum')
    def _compute_final_yearly_costs(self):
        for contract in self:
            contract.final_yearly_costs = contract.l10n_sa_wage_with_allowances_sum * 12
