# -*- coding: utf-8 -*-
from odoo import models, fields


class HrVersion(models.Model):
    _inherit = 'hr.version'


    l10n_sa_housing_allowance = fields.Monetary(string='Saudi Housing Allowance')
    l10n_sa_transportation_allowance = fields.Monetary(string='Saudi Transportation Allowance')
    l10n_sa_other_allowances = fields.Monetary(string='Saudi Other Allowances')
    # related attribute should be included such that each field contains same value as l10n_sa respective field
    transportation_allowance = fields.Monetary('Transportation',
                                            digits=(16, 2),
                                            help="Allowance towards Transportation", related="l10n_sa_transportation_allowance")
    housing_allowance = fields.Monetary('Housing',
                                     digits=(16, 2),
                                     help="Allowance towards Housing", related="l10n_sa_housing_allowance")
    mobile_allowance = fields.Monetary('Mobile',
                                    digits=(16, 2),
                                    help="Allowance towards Mobile")
    overtime_allowance = fields.Monetary('Overtime',
                                      digits=(16, 2),
                                      help="Allowance towards OverTime")
    work_allowance = fields.Monetary('Work',
                                  digits=(16, 2),
                                  help="Allowance towards Mobile")
    reward = fields.Monetary('Reward',
                          digits=(16, 2),
                          help="Reward")
    ticket = fields.Monetary('Ticket',
                          digits=(16, 2),
                          help="Ticket")
    other_allowance = fields.Monetary('Other',
                                   digits=(16, 2), related="l10n_sa_other_allowances")

    is_trans = fields.Boolean(string="Percent")
    is_house = fields.Boolean(string="Percent")
    is_mobile = fields.Boolean(string="Percent")
    is_over = fields.Boolean(string="Percent")
    is_work = fields.Boolean(string="Percent")
    is_reward = fields.Boolean(string="Percent")
    is_ticket = fields.Boolean(string="Percent")
    is_other = fields.Boolean(string="Percent")

    gosi = fields.Float(string="Gosi Saudi", compute='_compute_gosi', readonly='0', required=False, default=0.0)
    gosi_in_payslip = fields.Boolean(string="Gosi Not Appear In PaySlip")
    country_name = fields.Char(string="Nationality", related='employee_id.country_id.code', required=False)
    end_of_service = fields.Date('Original End Date')
    is_terminated = fields.Boolean('Terminated')
    trial_date_start = fields.Date()
    working_hours = fields.Float()
    total_des = fields.Float('Total Deserved')

    def _compute_gosi(self):
        for record in self:
            if record.employee_id.country_id.code == 'SA':
                if record.is_house == False:
                    record.gosi = (record.wage + record.housing_allowance) * 0.10
                else:
                    record.gosi = (record.wage + (record.wage * record.housing_allowance / 100)) * 0.10
            else:
                record.gosi = 0.0
