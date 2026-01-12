# -*- coding: utf-8 -*-
# from odoo import http


# class QsRealYearlyCost(http.Controller):
#     @http.route('/qs_real_yearly_cost/qs_real_yearly_cost', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/qs_real_yearly_cost/qs_real_yearly_cost/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('qs_real_yearly_cost.listing', {
#             'root': '/qs_real_yearly_cost/qs_real_yearly_cost',
#             'objects': http.request.env['qs_real_yearly_cost.qs_real_yearly_cost'].search([]),
#         })

#     @http.route('/qs_real_yearly_cost/qs_real_yearly_cost/objects/<model("qs_real_yearly_cost.qs_real_yearly_cost"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('qs_real_yearly_cost.object', {
#             'object': obj
#         })

