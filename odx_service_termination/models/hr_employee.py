# -*- coding: utf-8 -*-
from odoo import api, fields, models


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    # In Odoo 19, contract structure changed - making this a simple editable field
    joining_date = fields.Date(
        string='Joining Date',
        help="Employee joining date")


# hr.employee.base removed in Odoo 19 - adding field directly to hr.employee
class HrEmployeeCode(models.Model):
    _inherit = "hr.employee"

    employee_code = fields.Char('Employee Code', required=False, readonly=False, copy=False)

