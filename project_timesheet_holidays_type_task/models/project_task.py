# Copyright 2026 glueckkanja AG
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models
from odoo.fields import Domain


class ProjectTask(models.Model):
    _inherit = "project.task"

    def _get_leave_type_timesheet_tasks(self):
        # sudo: only the task ids are read, so that tasks set on time off types of
        # other companies or on archived types stay protected as well
        return (
            self.env["hr.leave.type"]
            .sudo()
            .with_context(active_test=False)
            .search([("timesheet_task_id", "!=", False)])
            .timesheet_task_id
        )

    @api.depends_context("allowed_company_ids")
    def _compute_is_timeoff_task(self):
        res = super()._compute_is_timeoff_task()
        (self & self._get_leave_type_timesheet_tasks()).is_timeoff_task = True
        return res

    def _search_is_timeoff_task(self, operator, value):
        domain = super()._search_is_timeoff_task(operator, value)
        if domain is NotImplemented:
            return domain
        return Domain.OR(
            [domain, Domain("id", "in", self._get_leave_type_timesheet_tasks().ids)]
        )
