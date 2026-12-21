# Copyright (c) 2015 ACSONE SA/NV (<http://acsone.eu>)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class HrLeaveType(models.Model):
    _inherit = "hr.leave.type"

    date_start = fields.Date(string="Start Date")
    date_end = fields.Date(string="Expiry Date")
    use_validity_dates = fields.Boolean()
    restrict_dates = fields.Boolean(
        string="Restrict",
        help="Check this if you want to forbid requesting "
        "leaves outside this range, otherwise it will just "
        "display a warning to the user.",
    )

    _date_check = models.Constraint(
        "CHECK ( (use_validity_dates=FALSE) OR (date_start <= date_end))",
        "The start date must be anterior to the end date.",
    )

    def write(self, vals):
        # find all allocations of same leave type and update validity dates
        if "date_start" in vals or "date_end" in vals:
            allocations = self.env["hr.leave.allocation"].search(
                [("holiday_status_id", "in", self.ids)]
            )
            alloc_vals = {}
            # date_from is required on allocations: never empty it
            if vals.get("date_start"):
                alloc_vals["date_from"] = vals["date_start"]
            if "date_end" in vals:
                alloc_vals["date_to"] = vals["date_end"] or False
            if alloc_vals:
                allocations.write(alloc_vals)
        return super().write(vals)
