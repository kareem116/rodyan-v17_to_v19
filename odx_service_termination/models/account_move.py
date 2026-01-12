# -*- coding: utf-8 -*-
from odoo import models, fields


class AccountMove(models.Model):
    _inherit = 'account.move'

    termination_id = fields.Many2one('hr.termination', 'Termination', help='Termination Record')
