# -*- coding: utf-8 -*-
{
    'name': 'Custom Invoice Report',
    'version': '19.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Custom Invoice Report for Odoo 19',
    'license': 'LGPL-3',
    'description': """This module creates a custom Invoice report.""",
    'depends': ['account', 'base', 'web', 'l10n_sa_edi', 'qs_custom_invoices'],
    'data': [
        'report/paper_format.xml',
        'report/invoice_report.xml',
        'report/invoice_report_document.xml',
    ],
    'installable': True,
    'application': False,
}
