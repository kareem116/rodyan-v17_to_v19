# -*- coding: utf-8 -*-
# Copyright 2024 Mina Samir Wahib Gebrail (https://github.com/ambientWave)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).


from odoo import models, fields, api

class PayslipXlsx(models.AbstractModel):
    _name = 'report.mw_hr_payslip_xlsx_export.payslip_xlsx'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, lines):
        context = self._context
        sheet = workbook.add_worksheet('Payslip')
        bold = workbook.add_format({'bold': True})
        row_counter = 1
        print(data)
        # prepared_data = [value for key, value in data.items() if key.isdigit()]
        if data['context']['prepared_data']:
            prepared_data = data['context']['prepared_data']
            for slip in prepared_data:
                column_counter = 0
                # report_name = obj.name
                # for field in obj: 
                ''' somehow we cannot loop through object's attributes.
                the only ways are either to pack and unpack them in context or data '''
                #     print(field)
                # print(lines)

                print(slip)
                # print(context)
                # sheet.write(0, 0, 'Employee Name', bold) # row, column
                # sheet.write(1, 0, obj.employee_id.name)

                for key, value in slip.items():
                    print(f"{key}: {value}")
                    sheet.write(0, column_counter, key, bold)
                    sheet.write(row_counter, column_counter, value)
                    column_counter += 1
                # for index, (key, value) in enumerate(data.items()):
                #     print(value)
                #     if isinstance(value, (int, float, str)):

                #         sheet.write(0, index, key, bold)
                #         sheet.write(1, index, value)
                row_counter += 1
