# -*- coding: utf-8 -*-
# from odoo import http


# class MwHrPayslipXlsxExport(http.Controller):
#     @http.route('/mw_hr_payslip_xlsx_export/mw_hr_payslip_xlsx_export', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/mw_hr_payslip_xlsx_export/mw_hr_payslip_xlsx_export/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('mw_hr_payslip_xlsx_export.listing', {
#             'root': '/mw_hr_payslip_xlsx_export/mw_hr_payslip_xlsx_export',
#             'objects': http.request.env['mw_hr_payslip_xlsx_export.mw_hr_payslip_xlsx_export'].search([]),
#         })

#     @http.route('/mw_hr_payslip_xlsx_export/mw_hr_payslip_xlsx_export/objects/<model("mw_hr_payslip_xlsx_export.mw_hr_payslip_xlsx_export"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('mw_hr_payslip_xlsx_export.object', {
#             'object': obj
#         })

