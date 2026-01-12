# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class AttendanceConfig(models.TransientModel):
    _inherit = 'res.config.settings'

    long = fields.Char(
        config_parameter='nthub_hr_cam_attendance.long'
    )
    lat = fields.Char(
        config_parameter='nthub_hr_cam_attendance.lat'
    )
    working_from = fields.Float(
        config_parameter='nthub_hr_cam_attendance.working_from'
    )
    working_to = fields.Float(
        config_parameter='nthub_hr_cam_attendance.working_to'
    )
    max_distance = fields.Integer(
        config_parameter='nthub_hr_cam_attendance.max_distance'
    )
    behavior = fields.Selection(
        [('none', 'None'), ('record', 'check in at the same time of check out')],
        config_parameter='nthub_hr_cam_attendance.behavior'
    )
    hr_attendance_face_rec = fields.Boolean(
        config_parameter='nthub_hr_cam_attendance.hr_attendance_face_rec'
    )