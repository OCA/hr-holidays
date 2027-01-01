# Copyright (c) 2015 ACSONE SA/NV (<http://acsone.eu>)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HrLeave(models.Model):
    _inherit = "hr.leave"

    warning_validity = fields.Char(compute="_compute_warning_range")
    restrict_dates = fields.Boolean(
        string="Restrict dates", related="holiday_status_id.restrict_dates"
    )

    @api.depends("holiday_status_id", "request_date_from", "request_date_to")
    def _compute_warning_range(self):
        for record in self:
            try:
                record.with_context(
                    compute_warning_range=True
                )._check_leave_type_validity()
            except ValidationError as e:
                record.warning_validity = e.args[0]
            else:
                record.warning_validity = False

    @api.constrains("holiday_status_id", "request_date_from", "request_date_to")
    def _check_leave_type_validity(self):
        if not self.env.context.get("compute_warning_range", False):
            self = self.filtered("restrict_dates")
            # TODO: filter out the ones with allocation?
        # copied from the code before in Odoo standard
        # https://github.com/odoo/odoo/pull/96545/files
        for leave in self:
            vstart = leave.holiday_status_id.date_start
            vstop = leave.holiday_status_id.date_end
            # Compare the dates requested by the employee, not the UTC datetimes
            dfrom = leave.request_date_from
            dto = leave.request_date_to
            if vstart and vstop:
                if dfrom and dto and (dfrom < vstart or dto > vstop):
                    raise ValidationError(
                        self.env._(
                            "%(leave_type)s are only valid between %(start)s "
                            "and %(end)s",
                            leave_type=leave.holiday_status_id.display_name,
                            start=vstart,
                            end=vstop,
                        )
                    )
            elif vstart:
                if dfrom and (dfrom < vstart):
                    raise ValidationError(
                        self.env._(
                            "%(leave_type)s are only valid starting from %(date)s",
                            leave_type=leave.holiday_status_id.display_name,
                            date=vstart,
                        )
                    )
            elif vstop:
                if dto and (dto > vstop):
                    raise ValidationError(
                        self.env._(
                            "%(leave_type)s are only valid until %(date)s",
                            leave_type=leave.holiday_status_id.display_name,
                            date=vstop,
                        )
                    )

    def _action_validate(self, check_state=True):
        # Prevent to validate a leave request if it is not in the validity range
        for holiday in self:
            if holiday.warning_validity:
                raise ValidationError(holiday.warning_validity)
        return super()._action_validate(check_state=check_state)
