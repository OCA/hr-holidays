from odoo.addons.base.tests.common import BaseCommon


class TestHolidaysType(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.HrLeaveType = cls.env["hr.leave.type"]

    def test_name_get_no_code(self):
        name = "test"
        leave = self.HrLeaveType.create({"name": name})
        self.assertEqual(leave.display_name, name)

    def test_name_get_code(self):
        name = "test"
        code = "123"
        leave = self.HrLeaveType.create({"name": name, "code": code})
        self.assertEqual(leave.display_name, f"{code} - {name}")

    def test_requested_display_name_with_code(self):
        employee = self.env["hr.employee"].create({"name": "Test Employee"})
        leave = self.HrLeaveType.create(
            {"name": "test", "code": "123", "requires_allocation": "yes"}
        )
        display_name = leave.with_context(employee_id=employee.id).display_name
        self.assertFalse(display_name.startswith("123 - "))
        self.assertIn("test", display_name)
