# -*- coding: utf-8 -*-
# Copyright 2024 Mina Samir Wahib Gebrail (https://github.com/ambientWave)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl.html).
{
    'name': "mw_hr_payslip_xlsx_export",

    'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
Long description of module's purpose
    """,

    'author': "Mina Samir Wahib",
    'website': "https://github.com/ambientWave",
    'license': 'LGPL-3',

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/19.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '19.0.1.0.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'hr', 'hr_payroll', 'report_xlsx'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
        'report/hr_payslip_report.xml',
        'wizard/selector_views.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

