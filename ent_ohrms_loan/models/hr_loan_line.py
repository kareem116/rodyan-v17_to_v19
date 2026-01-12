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
from odoo import fields, models, _
from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo.exceptions import ValidationError, UserError

class HrLoanLine(models.Model):
    """
        Class for creating installment details
    """
    _name = "hr.loan.line"
    _description = "Installment Line"

    date = fields.Date(string="Payment Date", required=True,
                       help="Date of the payment")
    employee_id = fields.Many2one(comodel_name='hr.employee', string="Employee",
                                  help="Employee")
    amount = fields.Float(string="Amount", required=True, help="Amount")
    paid = fields.Boolean(string="Paid", help="Paid", required=False,)
    is_rescheduled = fields.Boolean(string="Rescheduled", help="Rescheduled")
    loan_id = fields.Many2one(comodel_name='hr.loan', string="Loan Ref.",
                              help="Loan", ondelete='cascade', index=True)
    payslip_id = fields.Many2one(comodel_name='hr.payslip',
                                 string="Payslip Ref.",
                                 help="Payslip")

    def unlink(self):
        for line in self:
            if line.paid:
                raise ValidationError(_('Can not delete paid line'))
        return super(HrLoanLine, self).unlink()

    def action_skip_installment(self):
        if self.paid:
            raise ValidationError(_('You cannot skip an installment which was deducted from employee'))
        elif self.amount == 0:
            raise ValidationError(_('You cannot skip an already skipped installment'))
        elif self.is_rescheduled:
            raise ValidationError(_('You cannot skip a rescheduled installment'))
        else:
            
            installments_date_greater_than_skipped = self.loan_id.loan_line_ids.filtered(
                    lambda line: line.date > self.date).sorted(key=lambda rec: rec.date)
            # for line in installments_date_greater_than_skipped:
            #     line.date = line.date + relativedelta(months=1)
            last_date = installments_date_greater_than_skipped[-1].date

            self.create({
                'date': last_date + relativedelta(months=1),
                'amount': self.amount,
                'employee_id': self.employee_id.id,
                'loan_id': self.loan_id.id})
            self.amount = 0
            return True

