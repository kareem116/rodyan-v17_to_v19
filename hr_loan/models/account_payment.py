# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    loan_type_id = fields.Many2one('hr.loan.type', string="Loan-Advance Type")
    is_loan = fields.Boolean(default=False)

    @api.depends('journal_id', 'partner_id', 'partner_type', 'is_loan', 'loan_type_id')
    def _compute_destination_account_id(self):
        super()._compute_destination_account_id()
        for pay in self:
            # Override destination account for loan payments
            if pay.is_loan and pay.partner_type == 'supplier' and pay.loan_type_id and pay.loan_type_id.default_account:
                pay.destination_account_id = pay.loan_type_id.default_account









