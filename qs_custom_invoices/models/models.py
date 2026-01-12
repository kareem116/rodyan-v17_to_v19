from odoo import models, fields, api, _
from datetime import datetime, date, timedelta
from odoo.exceptions import ValidationError
from dateutil import relativedelta
class AccountMove(models.Model):
    _inherit = 'account.move.line'

    has_abnormal_deferred_dates = fields.Boolean(string="Has Abnormal Deferred Dates")


class AccountMove(models.Model):
    _inherit = 'account.move'


    invoice_datetime= fields.Datetime(string='Invoice Date and Time', )

    def action_post(self):
        res = super(AccountMove, self).action_post()
        for record in self:
            record.invoice_datetime = fields.Datetime.now()
        return res

    reference = fields.Char(string = 'Reference', readonly=False, store=True)
