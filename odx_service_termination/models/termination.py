# -*- coding: utf-8 -*-
import time
from odoo import exceptions, models, fields, api, _, Command
from datetime import datetime
from .. import utils
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)


class Termination(models.Model):
    _name = 'hr.termination'
    _description = 'Service Termination'
    _rec_name = 'termination_code'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    def get_contracts(self):
        contract_obj = self.env['hr.version']
        contract_ids = []
        for termination in self:
            employee = termination.employee_id
            # only running contracts are fetched
            clause_final = [('employee_id', '=', employee.id), ('state', '=', 'open')]
            contract_ids = contract_obj.search(clause_final)
        return contract_ids

    def calculate_vacation(self):
        holiday_obj = self.env['hr.leave']
        holiday_records = holiday_obj.search([('employee_id', '=', self.employee_id.id),
                                              ('state', '=', 'validate')])
        total_leave = 0
        total_leave_taken = 0
        if holiday_records:
            for holiday in holiday_records:
                total_leave_taken += holiday.number_of_days
        if total_leave > total_leave_taken:
            return total_leave - total_leave_taken
        else:
            return 0

    # is_clearance = fields.Boolean(string="Is Clearance", )
    # TODO include store attribute
    termination_code = fields.Char('Termination NO', default='Service Termination')
    date = fields.Date('Application Date', default=fields.Date.today())
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee', required=True )
    employee_code = fields.Char(related='employee_id.name')
    contract_id = fields.Many2one('hr.version', 'Contract', required=True)
    job_id = fields.Many2one('hr.job', 'Job Title', related='employee_id.job_id')
    job_ending_date = fields.Date('Job Ending Date', required=True, default=fields.Date.today(), store=True)
    hire_date = fields.Date('Join Date', related='contract_id.date_start', required=True, store=True)
    approved_by = fields.Many2one('res.users', 'Approved By')
    approval_date = fields.Date('Approval Date')

    total_deserve = fields.Float('EOS Amount', store=True, compute='_calculate_severance', readonly=True,
                                 help="Calculation By Basic Salary + Housing Allowance + Transportation Allowance")
    total_deserve_amount = fields.Float('Total Deserved', compute='_compute_total_deserve_amount', readonly=True,
                                        help="EOS Amount + Leave Pay")
    from_years = fields.Float('From Years')
    to_years = fields.Float('To Years')
    basic_salary = fields.Float('Total Salary')
    manual_basic_salary = fields.Float('Maanual Total Salary', readonly=False)
    # min_months = fields.Float('Min Months', readonly=True, states={'draft': [('readonly', False)]})
    working_period = fields.Float('Working Period', compute='_compute_dates', readonly=True,
                                  help="Months Between Joining Date And Job Ending Date", store=True)
    period_in_years = fields.Float('Years', compute='_compute_dates', readonly=True,
                                   help="Years Between Joining Date And Job Ending Date", store=True)
    vacation_days = fields.Float('Remaining Leaves', compute='_compute_ending_date', readonly=True, store=True)
    salary_amount = fields.Float('Salary Amount', readonly=True, compute='_compute_contract_id')
    deserve_salary_amount = fields.Float('Leave Pay', compute='_compute_contract_id', readonly=True,
                                         help="Calculation By (Total Salary - Transportation Allowance)/ 30 ")
    deduction_amount = fields.Float('Deduction Amount', help="Amount to be deducted from EOS")
    deduction_reason_id = fields.Many2one('termination.deduction.reason', 'Deduction Reason')
    notes = fields.Text(string="Notes", required=False, )
    state = fields.Selection([('draft', _('Draft')),
                              ('review', _('Review')),
                              ('confirmed', _('Confirmed')),
                              ('approved', _('Approved')),
                              ('cancel', _('Cancelled')),
                              ], _('Status'), readonly=True, copy=False, default='draft',
                             help=_("Gives the status of the Termination"))

    terminating_reason = fields.Selection([('1', 'Expiration of the contract'),
                                           ('10',
                                            'Contract termination agreement between the employee and the employer'),
                                           ('11', 'Contract terminated by the employer'),
                                           ('12',
                                            'Employee leaving the work for one of the cases mentioned in KSA Article (81)'),
                                           ('13', 'Employee leaving the work as a result of force majeure'),
                                           ('14',
                                            'Female employee termination of an employment contract within 6 months of the marriage contract'),
                                           ('15',
                                            'Female employee termination of an employment contract within 3 months of the birth giving'),
                                           ('2',
                                            'Contract terminated by the employer for one of the cases mentioned in KSA Article (80)'),
                                           ('20', 'Contract termination by the employee'),
                                           ('21',
                                            'Leaving work for cases other than those mentioned in KSA Article (81)'),
                                           ('3', 'Employee resignation'),
                                           ('4', 'Every Year Working For Employee With One Month Salary'),
                                           ('22','Termination during preparation period - employee side'),
                                           ('23','Termination during preparation period - employer side'),],
                                          string='Reason For Termination')
    settlement_method = fields.Many2one(comodel_name='termination.payments', string='Settlement Method',
                                        help='Payment method for termination')
    move_id = fields.Many2one('account.move', 'Journal Entry', help='Journal Entry for Termination')
    company_id = fields.Many2one('res.company', readonly=True, string='Company', default=lambda self: self.env.company)
    journal_id = fields.Many2one('account.journal', 'Journal', help='Journal for journal entry')
    with_total = fields.Boolean(string="With Total Salary")
    # with_manual_assign = fields.Boolean(string="With manual assign")

    @api.depends('total_deserve', 'deserve_salary_amount', 'deduction_amount', 'with_total')
    def _compute_total_deserve_amount(self):
        # this where final sum and deduction take place
        for termination in self:
            if termination.with_total:
                termination.total_deserve_amount = termination.basic_salary + termination.total_deserve + termination.deserve_salary_amount - termination.deduction_amount
            else:
                termination.total_deserve_amount = termination.total_deserve + termination.deserve_salary_amount - termination.deduction_amount
            # termination.total_deserve_amount = termination.total_deserve + termination.deserve_salary_amount + termination.add_value - termination.loan_value - termination.ded_value

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            termination_code = self.env['ir.sequence'].browse(
                self.env.ref('odx_service_termination.service_termination_sequence').id).next_by_id()
            vals['termination_code'] = termination_code
            self.vacation_days = self.employee_id.remaining_leaves
            return super(Termination, self).create(vals_list)

    # @api.depends('job_ending_date')
    # def _compute_ending_date(self):
    #     if self.employee_id:
    #         remaining_vacation = self.employee_id.remaining_leaves + self.get_employee_balance_leave()
    #         remaining_vacation = self.employee_id.remaining_leaves
    #         self.vacation_days = remaining_vacation

    @api.depends('employee_id')  # , 'job_ending_date'
    def _compute_employee_id(self):
        if self.employee_id:
            vals = {'domain': {'contract_id': False}}
            self.job_id = self.employee_id.job_id.id if self.employee_id.job_id else False
            if self.employee_id.joining_date:
                self.hire_date = self.employee_id.joining_date
            # remaining_vacation = self.employee_id.remaining_leaves + self.get_employee_balance_leave()
            remaining_vacation = self.employee_id.remaining_leaves
            self.vacation_days = remaining_vacation
            self.contract_id = False
            contract_ids = self.get_contracts()
            if contract_ids:
                contracts = sorted(contract_ids, key=lambda x: x.date_start, reverse=True)
                self.contract_id = contracts[0].id
            return vals

    @api.depends('contract_id', 'employee_id', 'terminating_reason', 'settlement_method')
    def _compute_contract_id(self):
        for record in self:
            salary_amount = 0.0
            if record.contract_id and record.settlement_method:
                basic = record.contract_id.wage
                for field in record.settlement_method.field_ids:
                    if field.name == 'wage':
                        salary_amount += record.contract_id[field.name]
                    elif field.name == 'transportation_allowance':
                        salary_amount += (basic * (
                                record.contract_id.transportation_allowance / 100) if record.contract_id.is_trans else record.contract_id.transportation_allowance)
                    elif field.name == 'housing_allowance':
                        salary_amount += (basic * (
                                record.contract_id.housing_allowance / 100) if record.contract_id.is_house else record.contract_id.housing_allowance)
                    elif field.name == 'mobile_allowance':
                        salary_amount += (basic * (
                                record.contract_id.mobile_allowance / 100) if record.contract_id.is_mobile else record.contract_id.mobile_allowance)
                    elif field.name == 'overtime_allowance':
                        salary_amount += (basic * (
                                record.contract_id.overtime_allowance / 100) if record.contract_id.is_over else record.contract_id.overtime_allowance)
                    elif field.name == 'work_allowance':
                        salary_amount += (basic * (
                                record.contract_id.work_allowance / 100) if record.contract_id.is_work else record.contract_id.work_allowance)
                    elif field.name == 'reward':
                        salary_amount += (basic * (
                                record.contract_id.reward / 100) if record.contract_id.is_reward else record.contract_id.reward)
                    elif field.name == 'fuel_car':
                        salary_amount += (basic * (
                                record.contract_id.fuel_car / 100) if record.contract_id.is_fuel else record.contract_id.fuel_car)
                    elif field.name == 'ticket_allowance':
                        salary_amount += (basic * (
                                record.contract_id.ticket_allowance / 100) if record.contract_id.is_ticket else record.contract_id.ticket_allowance)
                    elif field.name == 'food_allowance':
                        salary_amount += (basic * (
                                record.contract_id.food_allowance / 100) if record.contract_id.is_food else record.contract_id.food_allowance)
                    elif field.name == 'other_allowance':
                        salary_amount += (basic * (
                                record.contract_id.other_allowance / 100) if record.contract_id.is_other else record.contract_id.other_allowance)
            # if record.manual_basic_salary != 0.0:
            #     print('@@@@@@@@@@')
            #     print('@@@@@@@@@@')
            #     print('@@@@@@@@@@')
            #     print('@@@@@@@@@@')
            #     total_deserve_amm = record.total_deserve_amount
            #     record.basic_salary = record.manual_basic_salary
            #     record.total_deserve_amount = total_deserve_amm
            # else:
            #     record.basic_salary = salary_amount
            # # record.basic_salary = salary_amount
            record.salary_amount = salary_amount
            
            # remaining_vacation = record.employee_id.remaining_leaves
            # record.vacation_days = remaining_vacation
            # timeoff_value = (salary_amount / 30) * record.vacation_days
            record.deserve_salary_amount = 0

    @api.depends('vacation_days')
    def _compute_vacation(self):
        if self.vacation_days:
            self.deserve_salary_amount = (self.salary_amount / 30) * self.vacation_days

    @api.depends('job_ending_date', 'hire_date')
    def _compute_dates(self):
        if self.job_ending_date and self.hire_date:
            start_date = datetime.strptime(str(self.hire_date), '%Y-%m-%d')
            end_date = datetime.strptime(str(self.job_ending_date), '%Y-%m-%d')
            months = utils.months_between(start_date, end_date)
            years = utils.years_between(start_date, end_date)
            self.working_period = months
            self.period_in_years = years

    @api.depends('working_period', 'terminating_reason', 'basic_salary', 'salary_amount')
    def _calculate_severance(self):
        total_severance = 0
        pass_duration = 0
        if self.terminating_reason in ['2', '20', '21', '22', '23']:  # for the zeros issues
            self.total_deserve = 0
        elif self.terminating_reason in ['1', '10', '11', '12', '13', '14', '15']:  # for the normal issues
            if self.working_period < 60: # less than 5 years
                self.total_deserve = self.working_period * 1 / 24 * self.salary_amount
            else:
                total_severance = 60 * 1 / 24 * self.salary_amount
                pass_duration = self.working_period - 60
                total_severance = total_severance + (pass_duration * 1 / 12 * self.salary_amount)
                self.total_deserve = total_severance
        elif self.terminating_reason == '3':  # Worst case resignation
            if self.working_period < 24:
                self.total_deserve = 0
            elif self.working_period < 60:
                self.total_deserve = self.working_period * 1 / 24 * 1 / 3 * self.salary_amount
            elif self.working_period < 120:
                total_severance = 60 * 1 / 24 * 2 / 3 * self.salary_amount
                pass_duration = self.working_period - 60
                self.total_deserve = total_severance + (pass_duration * 1 / 12 * 2 / 3 * self.salary_amount)
            else:
                total_severance = 60 * 1 / 24 * self.salary_amount
                pass_duration = self.working_period - 60
                self.total_deserve = total_severance + (pass_duration * 1 / 12 * self.salary_amount)

        elif self.terminating_reason == '4':  # for the one year one month issue
            self.total_deserve = self.period_in_years * self.basic_salary
        # elif self.terminating_reason in ['22', '23']:  # Termination during preparation period
        #     self.total_deserve = self.deserve_salary_amount - self.deduction_amount
        
    def button_review(self):
        self.state = 'review'

    def button_confirm(self):
        self.approved_by = self.env.user.id
        self.approval_date = fields.Date.today()
        self.state = 'confirmed'
        self.contract_id.end_of_service = self.contract_id.date_end
        self.contract_id.date_end = self.job_ending_date
        self.contract_id.is_terminated = True

    def button_cancel(self):
        if self.state not in ['confirmed', 'approved']:
            self.state = 'cancel'
        elif self.move_id and self.move_id.state == 'draft':
            self.contract_id.date_end = self.contract_id.end_of_service
            self.contract_id.is_terminated = False
            self.contract_id.end_of_service = False
            self.move_id.unlink()
        elif self.state in ['confirmed']:
            self.contract_id.date_end = self.contract_id.end_of_service
            self.contract_id.is_terminated = False
            self.state = 'cancel'
        else:
            raise UserError(_('You cannot delete a termination document'
                              ' which is posted Entries!'))

    def unlink(self):
        for termination in self:
            if termination.state not in ['draft', 'review', 'cancel']:
                raise UserError(_('You cannot delete a termination document'
                                  ' which is not draft or review or cancelled!'))
        return super(Termination, self).unlink()

    def validate_termination(self):

        if self.settlement_method:
            move_obj = self.env['account.move']
            timenow = time.strftime('%Y-%m-%d')

            line_ids = []
            name = _('Termination for ') + self.employee_id.name
            move = {
                'narration': name,
                'ref': self.termination_code,
                'date': self.approval_date or timenow,
                'termination_id': self.id,
                'journal_id': self.journal_id.id,
            }

            total_amount = self.total_deserve_amount
            eos_amount = self.total_deserve
            leave_amount = self.deserve_salary_amount
            basic_salary = self.basic_salary
            deduction_amount = self.deduction_amount
            debit_account_id = self.settlement_method.debit_account_id.id or False
            credit_account_id = self.settlement_method.credit_account_id.id or False

            leave_debit_account_id = self.settlement_method.leave_debit_account_id.id or False
            leave_credit_account_id = self.settlement_method.leave_credit_account_id.id or False
            salary_debit_account_id = self.settlement_method.salary_debit_account_id.id or False
            salary_credit_account_id = self.settlement_method.salary_credit_account_id.id or False
            deduction_debit_account_id = self.settlement_method.deduction_debit_account_id.id or False
            deduction_credit_account_id = self.settlement_method.deduction_credit_account_id.id or False

            if not self.settlement_method:
                raise UserError(_('Please Set payment method'))

            if total_amount <= 0:
                raise UserError(_('Please Set Amount'))

            if not self.journal_id:
                raise UserError(_('Please Set Journal'))
            # address_home_id needs to be upgraded
            if not self.employee_id:
                raise UserError(_('Please Set Related Partner For Employee'))

            partner_id = False
            if self.employee_id:
                partner_id = self.employee_id.user_partner_id.id

            if credit_account_id == leave_credit_account_id == salary_credit_account_id:
                if eos_amount:
                    debit_line = Command.create({
                            'name': 'Termination',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': debit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': eos_amount,
                            'credit': 0.0,
                        })
                    line_ids.append(debit_line)
                if leave_amount:
                    debit_line = Command.create({
                            'name': 'Leaves',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': leave_debit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': leave_amount,
                            'credit': 0.0,
                        })
                    line_ids.append(debit_line)
                if basic_salary:
                    debit_line = Command.create({
                            'name': 'Total Salary',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': salary_debit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': basic_salary,
                            'credit': 0.0,
                        })
                    line_ids.append(debit_line)
                credit_line = Command.create({
                        'name': 'Total',
                        'date': self.approval_date or timenow,
                        'partner_id': False,
                        'account_id': credit_account_id,
                        'journal_id': self.journal_id.id,
                        'debit': 0.0,
                        'credit': eos_amount + leave_amount + basic_salary,
                    })
                line_ids.append(credit_line)

            else:
                if eos_amount:
                    if not credit_account_id or not debit_account_id:
                        raise UserError(_('Please Set EOS credit/debit account '))
                    if debit_account_id:
                        debit_line = Command.create({
                            'name': 'Termination',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': debit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': eos_amount,
                            'credit': 0.0,
                        })
                        line_ids.append(debit_line)

                    if credit_account_id:
                        credit_line = Command.create({
                            'name': 'Termination',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': credit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': 0.0,
                            'credit': eos_amount,
                        })
                        line_ids.append(credit_line)
                if leave_amount:
                    if not leave_credit_account_id or not leave_debit_account_id:
                        raise UserError(_('Please Set Leave credit/debit account '))
                    if leave_debit_account_id:
                        debit_line = Command.create({
                            'name': 'Leaves',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': leave_debit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': leave_amount,
                            'credit': 0.0,
                        })
                        line_ids.append(debit_line)

                    if leave_credit_account_id:
                        credit_line = Command.create({
                            'name': 'Leaves',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': leave_credit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': 0.0,
                            'credit': leave_amount,
                        })
                        line_ids.append(credit_line)
                ###########
                if basic_salary:
                    if not salary_credit_account_id or not salary_debit_account_id:
                        raise UserError(_('Please Set Salary credit/debit account '))
                    if salary_debit_account_id:
                        debit_line = Command.create({
                            'name': 'Total Salary',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': salary_debit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': basic_salary,
                            'credit': 0.0,
                        })
                        line_ids.append(debit_line)

                    if salary_credit_account_id:
                        credit_line = Command.create({
                            'name': 'Total Salary',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': salary_credit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': 0.0,
                            'credit': basic_salary,
                        })
                        line_ids.append(credit_line)

            ###########
                if deduction_amount:
                    if not deduction_credit_account_id or not salary_debit_account_id:
                        raise UserError(_('Please Set Deduction credit/debit account '))
                    if deduction_debit_account_id:
                        debit_line = Command.create({
                            'name': 'Deduction',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': deduction_debit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': deduction_amount,
                            'credit': 0.0,
                        })
                        line_ids.append(debit_line)

                    if deduction_credit_account_id:
                        credit_line = Command.create({
                            'name': 'Deduction',
                            'date': self.approval_date or timenow,
                            'partner_id': False,
                            'account_id': deduction_credit_account_id,
                            'journal_id': self.journal_id.id,
                            'debit': 0.0,
                            'credit': deduction_amount,
                        })
                        line_ids.append(credit_line)

            move.update({'line_ids': line_ids})
            move_id = move_obj.create(move)

            self.write(
                {'move_id': move_id.id, 'state': 'approved', })
            
            self.contract_id.total_des = self.total_deserve_amount
        return True

    def open_entries(self):
        context = dict(self._context or {}, search_default_termination_id=self.ids, default_termination_id=self.ids)
        return {
            'name': _('Journal Entries'),
            'view_mode': 'tree,form',
            'res_model': 'account.move',
            'domain': [('id', '=', self.move_id.id)],
            'view_id': False,
            'type': 'ir.actions.act_window',
            'context': context,
        }


class TerminationDeductioReason(models.Model):
    _name = "termination.deduction.reason"
    _rec_name = 'reason'

    reason = fields.Char('Reason')
    # termination_ids = fields.One2many('hr.termination', 'deduction_reason_id')

class TerminationsPayments(models.Model):
    _name = "termination.payments"
    _description = 'Termination Payments'

    name = fields.Char('Name', required=True, help='Payment name')

    field_ids = fields.Many2many('ir.model.fields', 'termination_field_rel', 'termination_id', 'field_id',
                                 'Calculation Lines',
                                 domain=[('model_id.model', '=', 'hr.version'), ('ttype', 'in', ['float', 'monetary'])])

    debit_account_id = fields.Many2one('account.account', 'EOS Debit Account', required=False,
                                       help='EOS Debit account for journal entry')
    credit_account_id = fields.Many2one('account.account', 'EOS Credit Account', required=False,
                                        help='EOS Credit account for journal entry')

    leave_debit_account_id = fields.Many2one('account.account', 'Leave Debit Account', required=False,
                                             help='Leave Debit account for journal entry')
    leave_credit_account_id = fields.Many2one('account.account', 'Leave Credit Account', required=False,
                                              help='Leave Credit account for journal entry')
    salary_debit_account_id = fields.Many2one('account.account', 'Total Salary Debit Account', required=False,
                                             help='Leave Debit account for journal entry')
    salary_credit_account_id = fields.Many2one('account.account', 'Total Salary Credit Account', required=False,
                                              help='Leave Credit account for journal entry')

    deduction_debit_account_id = fields.Many2one('account.account', 'Deduction Debit Account', required=False,
                                             help='Deduction Debit account for journal entry')
    deduction_credit_account_id = fields.Many2one('account.account', 'Deduction Credit Account', required=False,
                                              help='Deduction Credit account for journal entry')
    company_id = fields.Many2one('res.company', readonly=False, string='Company', default=lambda self: self.env.company)
