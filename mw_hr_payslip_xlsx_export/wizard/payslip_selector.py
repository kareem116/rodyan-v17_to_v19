from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError

class PayslipXLSXExport(models.TransientModel):

    _name = 'payslip.xlsx.export'

    payslip_id = fields.Many2many('hr.payslip', column1='number',
                        column2='employee_id', column3='payslip_run_id', column4='date_from',
                        column5='date_to', string='Exported Payslips')

    def export_to_xlsx(self):
        data = {}
        counter = 0
        prepared_data = []
        for slip in self.payslip_id:
            extracted_values = {}
            lines = slip._get_line_values(['BASIC', 'GROSS', 'NET', 'ESIC', 'LO', 'TODED']) # 'BOU', 'DED', 'OLOAN',
            print(lines)
            extracted_values.update({'Employee': slip.employee_id.name,
                                    'Joining Date': slip.contract_id.date_start,
                                    'Payslip Name': slip.name,
                                    'Jop Position': slip.contract_id.job_id.name,
                                    'Contract Type': slip.contract_id.contract_type_id.name,
                                    #'Payment Method': slip.payment_method, # custom
                                    #'Location Name': slip.location, # custom
                                    'Department': slip.department_id.name,
                                    #'Unit Work': slip.unit_work, # custom
                                    'Nationality': slip.employee_id.country_id.name,
                                    #'Information Insurance': slip.info_insurance, # custom
                                    'Bank Name': slip.employee_id.bank_account_id.bank_id.name,
                                    'IBAN': slip.employee_id.bank_account_id.acc_number,
                                    'Basic Wage': slip.basic_wage,
                                    'Housing Allowance': slip.contract_id.l10n_sa_housing_allowance,
                                    'Transportation Allowance': slip.contract_id.l10n_sa_transportation_allowance,
                                    'Other Allowances': slip.contract_id.l10n_sa_other_allowances,
                                    'Gross Wage': lines['BASIC'][slip.id]['total'] or None,
                                    

                                    })
            data[counter] = extracted_values
            # prepared_data.append(extracted_values)
            # counter += 1
            # employee_id
            # join_date
            # name
            # job_position
            # contract_type
            # payment_method
            # location
            # department_id
            # unit_work
            # nationality
            # info_insurance
            # bank_name
            # iban
            # basic_wage
            # l10n_sa_housing_allowance
            # l10n_sa_transportation_allowance
            # l10n_sa_other_allowances
            # gross_wage
            # employee_soical_insurance
            # bonus
            # deduction
            # old loans
            # loans
            # total deduction
            # net_wage
        return {
            'data': data,
            'type': 'ir.actions.report',
            'report_name': 'mw_hr_payslip_xlsx_export.payslip_xlsx',
            'report_type': 'xlsx',
            'report_file': "Payslip.xlsx",
            'context': {'prepared_data': prepared_data}
        }