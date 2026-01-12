# -*- coding: utf-8 -*-
# Copyright 2024 Mina Samir Wahib Gebrail (https://github.com/ambientWave)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).


from odoo import models, fields, api

class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    def export_to_xlsx(self):
        data = {}
        counter = 0
        prepared_data = []
        for slip in self:
            extracted_values = {}
            lines = slip._get_line_values(['BASIC', 'GROSS', 'BOU', 'DEDUCTION', 'OLOAN', 'NET', 'ESIC', 'LO', 'TODED']) # 
            print(lines)
            extracted_values.update({'Employee': slip.employee_id.name,
                                    'Joining Date': slip.contract_id.date_start,
                                    'Payslip Name': slip.name,
                                     'ID': slip.employee_id.identification_id,
                                    'Job Position': slip.contract_id.job_id.name,
                                    'Contract Type': slip.contract_id.contract_type_id.name,
                                    'Payment Method': slip.payment_method, # custom
                                    'Location Name': slip.location, # custom
                                    'Department': slip.department_id.name,
                                    'Unit Work': slip.unit_work, # custom
                                    'Nationality': slip.employee_id.country_id.name,
                                    'Information Insurance': slip.info_insurance, # custom
                                    'Bank Name': slip.employee_id.bank_account_id.bank_id.name,
                                    'IBAN': slip.employee_id.bank_account_id.acc_number,
                                    'Basic Wage': slip.basic_wage,
                                    'Housing Allowance': slip.contract_id.l10n_sa_housing_allowance,
                                    'Transportation Allowance': slip.contract_id.l10n_sa_transportation_allowance,
                                    'Other Allowances': slip.contract_id.l10n_sa_other_allowances,
                                    'Gross Wage': lines['GROSS'][slip.id]['total'] or None,
                                    'Employee Social Insurance': -lines['ESIC'][slip.id]['total'] or None,
                                    'Bonus': lines['BOU'][slip.id]['total'] or None,
                                    'Deduction': lines['DEDUCTION'][slip.id]['total'] or None,
                                    'Old Loans': lines['OLOAN'][slip.id]['total'] or None,
                                    'Loans': lines['LO'][slip.id]['total'] or None,
                                    'Total Deduction': lines['TODED'][slip.id]['total'] or None,
                                    'Net Wage': lines['NET'][slip.id]['total'] or None,
                                    })
            data[counter] = extracted_values
            prepared_data.append(extracted_values)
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

        # Return the file as a binary attachment

        return {
            'data': data,
            'type': 'ir.actions.report',
            'report_name': 'mw_hr_payslip_xlsx_export.payslip_xlsx',
            'report_type': 'xlsx',
            'report_file': "Payslip.xlsx",
            'context': {'prepared_data': prepared_data}
        }
