# -*- coding: utf-8 -*-
# from odoo import http


# class QsCustomInvoices(http.Controller):
#     @http.route('/qs_custom_invoices/qs_custom_invoices', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/qs_custom_invoices/qs_custom_invoices/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('qs_custom_invoices.listing', {
#             'root': '/qs_custom_invoices/qs_custom_invoices',
#             'objects': http.request.env['qs_custom_invoices.qs_custom_invoices'].search([]),
#         })

#     @http.route('/qs_custom_invoices/qs_custom_invoices/objects/<model("qs_custom_invoices.qs_custom_invoices"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('qs_custom_invoices.object', {
#             'object': obj
#         })

