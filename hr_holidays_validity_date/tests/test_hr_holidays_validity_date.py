# Copyright (c) 2015 ACSONE SA/NV (<http://acsone.eu>)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from datetime import date

from odoo.exceptions import ValidationError
from odoo.tests import common


class TestHrHolidaysValidityDate(common.TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        cls.holidays_obj = cls.env["hr.leave"]
        cls.type01 = cls.env["hr.leave.type"].create(
            {"name": "Leave Type", "requires_allocation": False}
        )
        cls.employee01 = cls.env["hr.employee"].create({"name": "Employee"})

    def _leave_vals(self, date_from, date_to):
        return {
            "employee_id": self.employee01.id,
            "name": "test",
            "holiday_status_id": self.type01.id,
            "request_date_from": date_from,
            "request_date_to": date_to,
        }

    def test_holidays_without_validity(self):
        leave = self.holidays_obj.create(
            self._leave_vals(date(2025, 1, 6), date(2025, 1, 7))
        )
        self.assertFalse(leave.warning_validity)

    def test_holidays_validity(self):
        self.type01.write(
            {
                "use_validity_dates": True,
                "restrict_dates": True,
                "date_start": date(2025, 1, 6),
                "date_end": date(2025, 1, 7),
            }
        )
        with self.assertRaises(ValidationError):
            self.holidays_obj.create(
                self._leave_vals(date(2025, 1, 7), date(2025, 1, 8))
            )

        self.type01.restrict_dates = False
        leave = self.holidays_obj.create(
            self._leave_vals(date(2025, 1, 9), date(2025, 1, 9))
        )
        self.assertTrue(leave.warning_validity)
        with self.assertRaises(ValidationError):
            leave._action_validate()

    def test_holidays_validity_employee_timezone(self):
        """The range is checked on the requested dates, not on UTC."""
        self.employee01.resource_calendar_id.tz = "Pacific/Auckland"
        self.employee01.tz = "Pacific/Auckland"
        self.type01.write(
            {
                "use_validity_dates": True,
                "restrict_dates": True,
                "date_start": date(2025, 1, 6),
                "date_end": date(2025, 1, 7),
            }
        )
        leave = self.holidays_obj.create(
            self._leave_vals(date(2025, 1, 6), date(2025, 1, 6))
        )
        self.assertLess(leave.date_from.date(), date(2025, 1, 6))
        self.assertFalse(leave.warning_validity)
