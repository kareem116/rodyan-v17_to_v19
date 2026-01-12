# -*- coding: utf-8 -*-
################################################################################
#
#    A part of OpenHRMS Project <https://www.openhrms.com>
#
#    Copyright (C) 2024-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Cybrosys Techno Solutions (odoo@cybrosys.com)
#
#    This program is under the terms of the Odoo Proprietary License v1.0
#    (OPL-1)
#    It is forbidden to publish, distribute, sublicense, or sell copies of the
#    Software or modified copies of the Software.
#
#    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
#    IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
#    DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
#    OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE
#    USE OR OTHER DEALINGS IN THE SOFTWARE.
#
################################################################################
from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo import api, fields, models, _, Command
from odoo.tests import Form
from odoo.exceptions import ValidationError, UserError


class HrLoan(models.Model):
    """Model for Loan Requests for employees."""
    _name = 'hr.loan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Loan Request"

    # @api.model
    # def default_get(self, field_list):
    #     """ Retrieve default values for specified fields. """
    #     result = super(HrLoan, self).default_get(field_list)
    #     if result.get('user_id'):
    #         ts_user_id = result['user_id']
    #     else:
    #         ts_user_id = self.env.context.get('user_id', self.env.user.id)
    #     result['employee_id'] = self.env['hr.employee'].search(
    #         [('user_id', '=', ts_user_id)], limit=1).id
    #     return result

    def _compute_loan_amount(self):
        """ calculate the total amount paid towards the loan. """
        total_paid = 0.0
        for loan in self:
            for line in loan.loan_line_ids:
                if line.is_rescheduled:
                    rescheduled_amount = line.amount
                elif line.paid:
                    total_paid += line.amount
            balance_amount = loan.loan_amount - total_paid
            loan.total_amount = loan.loan_amount
            loan.balance_amount = balance_amount
            loan.total_paid_amount = total_paid

    name = fields.Char(string="Loan Name", default="/", readonly=True,
                       help="Name of the loan")
    reason = fields.Char(string="Reason")
    employee_has_other_primary_loan = fields.Boolean('Employee Has Other Loans', default=False)
    is_combining_loan = fields.Boolean('Combining Loan', default=False)
    has_rescheduled_installments = fields.Boolean('Contains Rescheduled Installments', default=False)
    is_responsible_approve = fields.Boolean(compute="is_responsible_approve_chk", default=False)
    responsible_approve_id = fields.Many2one('res.users', string='Responsible for Approve', required=True,
                                 domain=lambda self: [('group_ids', '=', self.env.ref('ent_ohrms_loan.group_loan_request_approver').id)])
    date = fields.Date(string="Date", default=fields.Date.today(), readonly=True, help="Date")
    employee_id = fields.Many2one('hr.employee', string="Employee", required=True, help="Employee", domain=[('contract_id', '!=', False)])
    department_id = fields.Many2one('hr.department', related="employee_id.department_id", readonly=True,
                                    string="Department", help="Employee")
    installment = fields.Integer(string="No Of Installments", default=1, help="Number of installments")
    payment_date = fields.Date(string="Payment Start Date", required=True, default=fields.Date.today(), help="Date of "
                                                                                                             "the "
                                                                                                             "paymemt")
    loan_line_ids = fields.One2many('hr.loan.line', 'loan_id', string="Loan Line")
    company_id = fields.Many2one('res.company', 'Company', help="Company",
                                 default=lambda self: self.env.company.id,
                                 readonly=True)
    currency_id = fields.Many2one('res.currency', string='Currency', required=True, help="Currency",
                                  default=lambda self: self.env.user.company_id.currency_id)
    job_position = fields.Many2one('hr.job', related="employee_id.job_id", readonly=True, string="Job Position",
                                   help="Job position")
    loan_amount = fields.Float(string="Loan Amount", required=True, help="Loan amount")
    total_amount = fields.Float(string="Total Amount", store=True, readonly=True, compute='_compute_loan_amount',
                                help="Total loan amount")
    balance_amount = fields.Float(string="Balance Amount", store=True, compute='_compute_loan_amount',
                                  help="Balance amount")
    total_paid_amount = fields.Float(string="Total Paid Amount", store=True, compute='_compute_loan_amount',
                                     help="Total paid amount")
    loan_type_id = fields.Many2one('hr.loan.type', string="Loan-Advance Type")

    move_id = fields.Many2one('account.move', 'Accounting Entry', readonly=True, copy=False)
    state = fields.Selection([
        ('draft', 'Draft'), ('waiting_approval_1', 'Submitted'),
        ('approve', 'Approved'), ('refuse', 'Refused'), ('cancel', 'Canceled'),
    ], string="State", help="states of loan request", default='draft',
        tracking=True, copy=False, )

    @api.model
    def _search(self, args, offset=0, limit=None, order=None, access_rights_uid=None):
        args = [('loan_type_id.company_id', '=', self.env.company.id)] + args
        return super(HrLoan, self)._search(args, offset=offset, limit=limit, order=order,
                                                     access_rights_uid=access_rights_uid)
    
    @api.model
    def create(self, values):
        """creates a new HR loan record with the provided values."""
        # loan_count = self.env['hr.loan'].search_count(
        #     [('employee_id', '=', values['employee_id']),
        #      ('state', '=', 'approve'),
        #      ('balance_amount', '!=', 0)])
        # if loan_count:
        #     raise ValidationError(
        #         _("The employee has already a pending installment"))
        # else:
        # self.ensure_one()
        print(values['employee_id'])
        print(self)
        stored_loans_for_employee = self.search([('employee_id', '=', values['employee_id']), ('has_rescheduled_installments', '=', False)])
        print(stored_loans_for_employee)
        if stored_loans_for_employee:
            print('hi')
            values['employee_has_other_primary_loan'] = True
        values['name'] = self.env['ir.sequence'].next_by_code('hr.loan.seq') or ' '
        res = super(HrLoan, self).create(values)
        return res


    def write(self, values):
        if 'employee_id' in values:
            if values['employee_id'] != self.employee_id:
                stored_loans_for_employee = self.filtered(lambda loan: loan.employee_id.id == values['employee_id'] and loan.payment_date < self.payment_date and not loan.has_rescheduled_installments)
                if stored_loans_for_employee:
                    values['employee_has_other_primary_loan'] = True
        else:
            pass
        res = super(HrLoan, self).write(values)
        return res
    
    def action_compute_installment(self):
        """This automatically create the installment the employee need to pay
        to company based on payment start date and the no of installments."""
        for loan in self:
            # need a condition to refine when to remove an installment based on the fileds paid, is_rescheduled
            if not self.is_combining_loan:
                loan.loan_line_ids.unlink()
                date_start = datetime.strptime(str(loan.payment_date), '%Y-%m-%d')
                amount = loan.loan_amount / loan.installment
                for i in range(1, loan.installment + 1):
                    self.env['hr.loan.line'].create({
                        'date': date_start,
                        'amount': amount,
                        'employee_id': loan.employee_id.id,
                        'loan_id': loan.id})
                    date_start = date_start + relativedelta(months=1)
            else:
                date_start = datetime.strptime(str(loan.payment_date), '%Y-%m-%d')
                amount = loan.loan_amount / loan.installment
                for i in range(1, loan.installment + 1):
                    self.env['hr.loan.line'].create({
                        'date': date_start,
                        'amount': amount,
                        'employee_id': loan.employee_id.id,
                        'loan_id': loan.id})
                    date_start = date_start + relativedelta(months=1)
            loan._compute_loan_amount()
        return True

    def action_refuse(self):
        """Action to refuse the loan"""
        return self.write({'state': 'refuse'})

    def action_submit(self):
        """Action to submit the loan"""
        self.write({'state': 'waiting_approval_1'})

    def action_cancel(self):
        """Action to cancel the loan"""
        self.write({'state': 'cancel'})

    # def action_approve(self):
    #     """Approve loan by the manager"""
    #     for data in self:
    #         if not data.loan_line_ids:
    #             raise ValidationError(_("Please Compute installment"))
    #         else:
    #             self.write({'state': 'approve'})




    def action_reset_to_draft(self):
        moves = self.mapped('move_id')
        moves.filtered(lambda x: x.state == 'posted').button_cancel()
        # moves.unlink()
        self.write({'state': 'draft'})

    def action_approve(self):
        for data in self:
            if not data.loan_line_ids:
                raise ValidationError(_("Please Compute installment"))
            else:
                self.action_create_journal_entry()
                # self.action_create_payment()

                self.write({'state': 'approve'})

    def is_responsible_approve_chk(self):
        for rec in self:
            rec.is_responsible_approve = False
            if self.env.user.id == rec.responsible_approve_id.id and self.env.user.has_group('ent_ohrms_loan.group_loan_request_approver'):
                rec.is_responsible_approve = True

    @api.model
    def _prepare_journal_entry_line(self, account,partner=False, debit=0, credit=0):
        vals = {
            "date_maturity": self.date,
            "debit": debit,
            "credit": credit,
            "partner_id": False,
            "account_id": account
        }
        return vals

    # def action_create_journal_entry(self):
    #     config_parameter = self.env['ir.config_parameter'].sudo()
    #     debit_account_id = config_parameter.get_param("hr_loan.debit_account_id", False)
    #     credit_account_id = config_parameter.get_param("hr_loan.credit_account_id", False)
    #     journal = config_parameter.get_param("hr_loan.journal_id", False)
    #     if not debit_account_id :
    #         raise ValidationError(_("Please add debit account"))
    #     if not credit_account_id :
    #         raise ValidationError(_("Please add credit account"))
    #     if not journal :
    #         raise ValidationError(_("Please add journal"))
    #     move_lines = []
    #
    #     # add total debit journal item
    #     print(self.employee_id.address_home_id, "self.employee_id.user_partner_id")
    #     move_lines.append([0, 0, self._prepare_journal_entry_line(eval(debit_account_id),partner=self.employee_id.address_home_id.id, debit=self.total_amount)])
    #     # add total credit journal item
    #     move_lines.append([0, 0, self._prepare_journal_entry_line(eval(credit_account_id), credit=self.total_amount)])
    #     vals = {
    #         'date': self.date,
    #         'journal_id': eval(journal),
    #         'line_ids': move_lines
    #     }
    #     print(vals)
    #     self.env['account.move'].create(vals)
    #     return True

    def action_create_journal_entry(self):
        debit_account_id = self.loan_type_id.debit_account_id
        credit_account_id = self.loan_type_id.credit_account_id
        journal = self.loan_type_id.journal_id
        if not debit_account_id :
            raise ValidationError(_("Please add debit account"))
        if not credit_account_id :
            raise ValidationError(_("Please add credit account"))
        if not journal :
            raise ValidationError(_("Please add journal"))
        if not self.employee_id.address_id.id :
            partner = self.env['res.partner'].create(
                    {'name': self.employee_id.name,
                     'street': self.employee_id.address_id or False,
                     })
            self.employee_id.address_id = partner.id
        move_lines = []

        # add total debit journal item
        move_lines.append(Command.create(self._prepare_journal_entry_line(debit_account_id.id,partner=self.employee_id.address_id.id, debit=self.total_amount)))
        # add total credit journal item
        move_lines.append(Command.create(self._prepare_journal_entry_line(credit_account_id.id, credit=self.total_amount)))
        vals = {
            'date': self.date,
            'journal_id': journal.id,
            'line_ids': move_lines
        }
        # print(vals)
        move = self.env['account.move'].create(vals)
        self.move_id = move.id
        return True

    def action_create_payment(self):
        payment_obj = self.env['account.payment']
        payment_obj.create({
            'payment_type':'outbound',
            'partner_type':'supplier',
            'partner_id':self.employee_id.address_id.id,
            'amount':self.loan_amount,
            'loan_type_id':self.loan_type_id.id,
            'is_loan': True,
            'destination_account_id':self.loan_type_id.default_account.id,

        })

    def open_multiple_loan_wizard(self):
        return {
                'name': 'Employee has more than one running loan',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'employee.loan.multiple',
                'view_id': self.env.ref('ent_ohrms_loan.employee_multiple_loans_view_form').id,
                'target': 'new',
                'context': {'employee_id': self.employee_id.id, 'loan_id': self.id}
            }

    @api.depends('employee_id', 'employee_has_other_primary_loan')
    def employee_loan_validation(self):
        """Method to check for existing running loans for selected employee"""
        print('Hi')
        try:
            self.ensure_one()
        # for rec in self:

            stored_loans_for_employee = self.filtered(lambda loan: loan.employee_id.id == self.employee_id.id and loan.payment_date < self.payment_date and not loan.has_rescheduled_installments)
            print(stored_loans_for_employee)
            if stored_loans_for_employee:
                self.employee_has_other_primary_loan = True
        except:
            pass
            


    def unlink(self):
        """Unlink loan lines"""
        for loan in self:
            if loan.state not in ('draft', 'cancel'):
                raise UserError(
                    'You cannot delete a loan which is not in draft or '
                    'cancelled state')
        return super(HrLoan, self).unlink()
