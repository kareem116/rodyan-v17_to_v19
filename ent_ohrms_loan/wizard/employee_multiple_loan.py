from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError

class EmployeeMultipleLoans(models.TransientModel):

    _name = 'employee.loan.multiple'

    reschedule_combine_remaining_loan_lines = fields.Boolean('Reschedule Remaining Installments?', default=False)
    employee_loan_line_ids = fields.Many2many('hr.loan.line', 'hr_loan_line_group_rel', 'date', 'amount', string='Remaining Installments',
                                    required=False, default=lambda self: self._compute_remaining_installments(),
                                    readonly=True)
    combining_installment_no = fields.Integer(string="No Of Installments", default=1, help="Number of installments")
    payment_date_of_combined_installments = fields.Date(string="Payment Start Date", required=True, default=fields.Date.today(), help="Date of "
                                                                                                             "the "
                                                                                                             "payment")
    remaining_loan_lines_amount = fields.Float('Sum of Remaining Installments', compute='_compute_remaining_installments_amount', store=True, readonly=True)
    new_loan_amount = fields.Float('New Loan Amount')
    total_loan_amount = fields.Float('Total Amount', compute='_compute_combined_installments_total', store=True, readonly=True)

    # @api.depends('reschedule_combine_remaining_loan_lines')
    def _compute_remaining_installments(self):
        # if self.reschedule_combine_remaining_loan_lines:
        context = self._context
        employee_remaining_installments = self.env['hr.loan.line'].search([('employee_id', '=', context.get('employee_id')), ('amount', '>', 0), ('paid', '=', False), ('loan_id.has_rescheduled_installments', '=', False)])

        self.remaining_loan_lines_amount = sum(employee_remaining_installments.mapped('amount'))
        return employee_remaining_installments
        # else:
        #     self.employee_loan_line_ids = None

    @api.depends('employee_loan_line_ids')
    def _compute_remaining_installments_amount(self):

        self.remaining_loan_lines_amount = sum(self.employee_loan_line_ids.mapped('amount'))

    @api.depends('new_loan_amount')
    def _compute_combined_installments_total(self):

        self.total_loan_amount = self.remaining_loan_lines_amount + self.new_loan_amount


    def action_proceed(self):
        context = self._context
        loan_ids = []
        for installment in self.employee_loan_line_ids:
            # remeber that all loaded records in field of self.employee_loan_line_ids are not paid or equal to zero
            installment.is_rescheduled = True
            if not installment.loan_id.id in loan_ids and installment.loan_id.id != context.get('loan_id'):
                loan_ids.append(installment.loan_id.id)
        if loan_ids:
            employee_loans = self.env['hr.loan'].browse(loan_ids)
            employee_loans.has_rescheduled_installments = True
            employee_combining_loan = self.env['hr.loan'].browse([context.get('loan_id')])
            employee_combining_loan.is_combining_loan = True
            employee_combining_loan.has_rescheduled_installments = True
            employee_combining_loan.installment = self.combining_installment_no
            if employee_combining_loan.payment_date > self.payment_date_of_combined_installments:
                raise ValidationError(_('You can not reschedule installments with a payment date that is before the original one'))
            else:
                employee_combining_loan.payment_date = self.payment_date_of_combined_installments
            employee_combining_loan.loan_amount = self.total_loan_amount
            employee_combining_loan.total_amount = self.total_loan_amount
            employee_combining_loan.action_compute_installment()