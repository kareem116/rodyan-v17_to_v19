from odoo import fields, api, models

class HrLoanType(models.Model):
    _name = 'hr.loan.type'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Loan Type"

    name = fields.Char()
    rule_code = fields.Char(string="كود قاعدة المرتبات")
    rule_structure_id = fields.Many2one('hr.payroll.structure', string='هيكل المرتب')
    default_account = fields.Many2one('account.account',string="Account name")

    credit_account_id = fields.Many2one('account.account', string="حساب الدائن")
    debit_account_id = fields.Many2one('account.account', string="حساب المدين")
    journal_id = fields.Many2one('account.journal', string='اليومية')

    company_id = fields.Many2one('res.company',string="Company name")

    @api.model
    def _search(self, args, offset=0, limit=None, order=None, access_rights_uid=None):
        args = [('company_id', '=', self.env.company.id)] + args
        return super(HrLoanType, self)._search(args, offset=offset, limit=limit, order=order,
                                                     access_rights_uid=access_rights_uid)
