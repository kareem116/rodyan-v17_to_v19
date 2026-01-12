from odoo import models, fields, api
from datetime import timedelta

class HrTermination(models.Model):
    _inherit = 'hr.termination'

    def button_confirm(self):
        res = super(HrTermination, self).button_confirm()
        self.create_approval_activity()
        return res

    def validate_termination(self):
        res = super(HrTermination, self).validate_termination()
        activities = self.env['mail.activity'].search([
            ('res_model_id', '=', self.env['ir.model']._get('hr.termination').id),
            ('res_id', '=', self.id),
            ('activity_type_id', '=', self.env.ref('mail.mail_activity_data_todo').id),
            ('user_id', '=', self.env.user.id),
        ])

        for activity in activities:
            activity.action_done()

        return res

    def create_approval_activity(self):
        approval_group = self.env.ref('qs_service_termination_approve.group_hr_service_termination_approval')
        
        users = self.env['res.users'].search([('group_ids', 'in', approval_group.id)])

        for user in users:
            activity_vals = {
                'res_model_id': self.env['ir.model']._get('hr.termination').id,
                'res_id': self.id,
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'summary': 'Service Termination Approval Required',
                'note': 'Please approve this service termination.',
                'user_id': user.id,
                'date_deadline': fields.Date.today()
            }
            self.env['mail.activity'].create(activity_vals)
