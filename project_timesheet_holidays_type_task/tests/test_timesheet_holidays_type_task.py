# Copyright 2026 glueckkanja AG
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import datetime

from dateutil.relativedelta import relativedelta

from odoo import SUPERUSER_ID
from odoo.exceptions import UserError, ValidationError

from odoo.addons.hr_timesheet.tests.test_timesheet import TestCommonTimesheet


class TestTimesheetHolidaysTypeTask(TestCommonTimesheet):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        # from next monday to next wednesday to avoid weekends of the working calendar
        cls.leave_start_datetime = datetime(2018, 2, 5)  # this is a monday
        cls.leave_end_datetime = cls.leave_start_datetime + relativedelta(days=2)

        cls.internal_project = cls.env.company.internal_project_id
        cls.internal_task_leaves = cls.env.company.leave_timesheet_task_id

        cls.type_project = cls.env["project.project"].create(
            {
                "name": "Special Absence Project",
                "allow_timesheets": True,
            }
        )
        cls.type_task = cls.env["project.task"].create(
            {
                "name": "Special Absence Task",
                "project_id": cls.type_project.id,
            }
        )

        cls.leave_type_with_task = (
            cls.env["hr.leave.type"]
            .sudo()
            .create(
                {
                    "name": "Absence with own project/task",
                    "requires_allocation": False,
                    "timesheet_project_id": cls.type_project.id,
                    "timesheet_task_id": cls.type_task.id,
                }
            )
        )
        cls.leave_type_default = (
            cls.env["hr.leave.type"]
            .sudo()
            .create(
                {
                    "name": "Absence with company default",
                    "requires_allocation": False,
                }
            )
        )
        cls.Requests = cls.env["hr.leave"].with_context(
            mail_create_nolog=True, mail_notrack=True
        )

    def _create_and_validate_leave(self, leave_type):
        leave = self.Requests.with_user(self.user_employee).create(
            {
                "name": "Leave",
                "employee_id": self.empl_employee.id,
                "holiday_status_id": leave_type.id,
                "request_date_from": self.leave_start_datetime,
                "request_date_to": self.leave_end_datetime,
            }
        )
        leave.with_user(SUPERUSER_ID).action_approve()
        return leave

    def test_timesheets_use_leave_type_project_and_task(self):
        leave = self._create_and_validate_leave(self.leave_type_with_task)
        self.assertTrue(leave.timesheet_ids)
        self.assertEqual(leave.timesheet_ids.project_id, self.type_project)
        self.assertEqual(leave.timesheet_ids.task_id, self.type_task)

    def test_employee_cannot_log_timesheet_on_leave_type_task(self):
        self.assertTrue(self.type_task.is_timeoff_task)
        # the task is not offered in the task dropdown of timesheets
        self.assertNotIn(
            self.type_task,
            self.env["project.task"].search([("is_timeoff_task", "=", False)]),
        )
        with self.assertRaises(UserError):
            self.env["account.analytic.line"].with_user(self.user_employee).create(
                {
                    "name": "my timesheet",
                    "project_id": self.type_project.id,
                    "task_id": self.type_task.id,
                    "date": self.leave_start_datetime.date(),
                    "unit_amount": 1,
                }
            )

    def test_timesheets_fall_back_to_company_default(self):
        leave = self._create_and_validate_leave(self.leave_type_default)
        self.assertTrue(leave.timesheet_ids)
        self.assertEqual(leave.timesheet_ids.project_id, self.internal_project)
        self.assertEqual(leave.timesheet_ids.task_id, self.internal_task_leaves)

    def test_timesheets_use_leave_type_project_without_task(self):
        self.leave_type_with_task.timesheet_task_id = False
        leave = self._create_and_validate_leave(self.leave_type_with_task)
        self.assertTrue(leave.timesheet_ids)
        self.assertEqual(leave.timesheet_ids.project_id, self.type_project)
        self.assertFalse(leave.timesheet_ids.task_id)

    def test_changing_project_resets_task(self):
        other_project = self.env["project.project"].create(
            {
                "name": "Other Project",
                "allow_timesheets": True,
            }
        )
        self.leave_type_with_task.timesheet_project_id = other_project
        self.assertFalse(self.leave_type_with_task.timesheet_task_id)

    def test_task_must_belong_to_project(self):
        other_project = self.env["project.project"].create(
            {
                "name": "Other Project",
                "allow_timesheets": True,
            }
        )
        with self.assertRaises(ValidationError):
            self.leave_type_with_task.sudo().write(
                {
                    "timesheet_project_id": other_project.id,
                    "timesheet_task_id": self.type_task.id,
                }
            )
        with self.assertRaises(ValidationError):
            self.leave_type_default.sudo().timesheet_task_id = self.type_task

    def test_project_and_task_must_match_company(self):
        other_company = self.env["res.company"].create({"name": "Other Company"})
        other_project = self.env["project.project"].create(
            {
                "name": "Other Company Project",
                "allow_timesheets": True,
                "company_id": other_company.id,
            }
        )
        other_task = self.env["project.task"].create(
            {
                "name": "Other Company Task",
                "project_id": other_project.id,
            }
        )
        leave_type = self.leave_type_default.sudo()
        leave_type.company_id = self.env.company
        with self.assertRaises(UserError):
            leave_type.write(
                {
                    "timesheet_project_id": other_project.id,
                    "timesheet_task_id": other_task.id,
                }
            )
