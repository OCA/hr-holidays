# Copyright 2026 glueckkanja AG
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class HrLeaveType(models.Model):
    _inherit = "hr.leave.type"
    _check_company_auto = True

    timesheet_project_id = fields.Many2one(
        comodel_name="project.project",
        check_company=True,
        domain="[('allow_timesheets', '=', True)]",
        help="""Project on which the timesheets generated for this time off type
are logged. If empty, the internal project of the employee's company is used.""",
    )
    timesheet_task_id = fields.Many2one(
        comodel_name="project.task",
        compute="_compute_timesheet_task_id",
        store=True,
        readonly=False,
        check_company=True,
        domain="[('project_id', '=', timesheet_project_id)]",
        help="""Task on which the timesheets generated for this time off type are
logged. If empty, the generated timesheets are linked to the project only,
without any task.""",
    )

    @api.depends("timesheet_project_id")
    def _compute_timesheet_task_id(self):
        for leave_type in self:
            if (
                leave_type.timesheet_task_id.project_id
                != leave_type.timesheet_project_id
            ):
                leave_type.timesheet_task_id = False

    @api.constrains("timesheet_project_id", "timesheet_task_id")
    def _check_timesheet_task_project(self):
        for leave_type in self:
            task = leave_type.timesheet_task_id
            if task and task.project_id != leave_type.timesheet_project_id:
                raise ValidationError(
                    self.env._(
                        "The timesheet task %(task)s of the time off type %(type)s "
                        "must belong to its timesheet project.",
                        task=task.display_name,
                        type=leave_type.display_name,
                    )
                )
