from odoo import api, fields, models


class HolidaysType(models.Model):
    _inherit = "hr.leave.type"

    code = fields.Char()

    @api.depends("code")
    def _compute_display_name(self):
        res = super()._compute_display_name()
        if self.requested_display_name():
            return res
        for record in self:
            if record.code:
                record.display_name = f"{record.code} - {record.display_name}"
        return res

    _sql_constraints = [
        (
            "code_uniq",
            "UNIQUE(code, company_id)",
            "The code must be unique per company!",
        )
    ]
