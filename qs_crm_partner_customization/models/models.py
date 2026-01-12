# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from odoo.exceptions import UserError
import ast
import logging

_logger = logging.getLogger(__name__)
class ResPartnerCustomSerial(models.Model):

    _inherit = "res.partner"

    partner_type = fields.Selection([
        ('client', 'Client'),
        ('vendor', 'Vendor'),
        ('other', 'Other')], string="Partner Type", required=False, default="client")
    partner_serial = fields.Char(string="Partner Serial", required=False, copy=False, readonly=True, index=True, default=lambda self: False)

    vat = fields.Char(string="VAT", required=False)

    @api.model_create_multi
    def create(self, vals_list):  # save button in the form view
        """
        """
        for vals in vals_list:
            if vals.get('partner_serial', False) == False:
                if vals.get('partner_type', False):
                    # added to account for partner_type
                    if vals['partner_type'] == 'client':
                        vals['partner_serial'] = self.env['ir.sequence'].next_by_code('res.partner.client.custom.serial') or _('New')
                    elif vals['partner_type'] == 'vendor':
                        print("vendor")
                        vals['partner_serial'] = self.env['ir.sequence'].next_by_code('res.partner.vendor.custom.serial') or _('New')
                    else:
                        pass
        return super(ResPartnerCustomSerial, self).create(vals_list)
    
    def write(self, vals):
        if 'partner_type' in vals:

            if vals['partner_type'] != self.partner_type:

                if vals['partner_type'] == 'client':
                    new_serial = self.env['ir.sequence'].next_by_code('res.partner.client.custom.serial') or _('New')
                    self.write({'partner_serial': new_serial})
                elif vals['partner_type'] == 'vendor':
                    new_serial = self.env['ir.sequence'].next_by_code('res.partner.vendor.custom.serial') or _('New')
                    self.write({'partner_serial': new_serial})
            else:
                pass
        return super(ResPartnerCustomSerial, self).write(vals)

    def unlink(self):
        if self['partner_type'] == 'client':
            partner_stored_data = self.env['res.partner'].sudo().search([('partner_type', '=', 'client'), ('id', '>', self.id)])
            if not partner_stored_data:
                sequence_stored_data = self.env['ir.sequence'].sudo().search([('code', '=', 'res.partner.client.custom.serial')])
                if sequence_stored_data.number_next_actual > 1:
                    sequence_stored_data.number_next_actual -= 1
        elif self['partner_type'] == 'vendor':
            partner_stored_data = self.env['res.partner'].sudo().search([('partner_type', '=', 'vendor'), ('id', '>', self.id)])
            if not partner_stored_data:
                sequence_stored_data = self.env['ir.sequence'].sudo().search([('code', '=', 'res.partner.vendor.custom.serial')])
                if sequence_stored_data.number_next_actual > 1:
                    sequence_stored_data.number_next_actual -= 1
        else:
            pass
        
        return super(ResPartnerCustomSerial, self).unlink()


class PurchaseOrderWithAnalyticAppliedToLines(models.Model):
    _name = "purchase.order"
    _inherit = ["purchase.order", "analytic.mixin"]

    analytic_distribution = fields.Json(
        inverse="_inverse_analytic_distribution",
    )

    @api.depends("order_line.analytic_distribution")
    def _compute_analytic_distribution(self):
        """If all order line have same analytic distribution set analytic_distribution.
        If no lines, respect value given by the user.
        """
        for po in self:
            if po.order_line:
                al = po.order_line[0].analytic_distribution or False
                for ol in po.order_line:
                    if ol.analytic_distribution != al:
                        al = False
                        break
                po.analytic_distribution = al

    def _inverse_analytic_distribution(self):
        """When set analytic_distribution set analytic distribution on all order lines"""
        for po in self:
            if po.analytic_distribution:
                po.order_line.write({"analytic_distribution": po.analytic_distribution})

    @api.onchange("analytic_distribution")
    def _onchange_analytic_distribution(self):
        """When change analytic_distribution set analytic distribution on all order lines"""
        if self.analytic_distribution:
            self.order_line.update(
                {"analytic_distribution": self.analytic_distribution}
            )

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, access_rights_uid=None):
        if self.env.user.has_group('qs_crm_partner_customization.own_purchases'):
            domain = [('user_id', '=', self.env.user.id)] + list(domain)
        return super(PurchaseOrderWithAnalyticAppliedToLines, self)._search(domain, offset=offset, limit=limit, order=order,
                                                     access_rights_uid=access_rights_uid)
