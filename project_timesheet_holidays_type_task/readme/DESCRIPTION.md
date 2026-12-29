Reintroduces the per-time-off-type timesheet configuration known from earlier Odoo versions.

Adds a *Timesheet Project* and *Timesheet Task* field on the time off type form. When a time off of that type is validated and the type has a project configured, the generated timesheet lines are logged on that project and task instead of the company-wide internal project and time off task configured in `project_timesheet_holidays`. Time off types without their own project keep using the company default.

Like the company-wide time off task, a task set on a time off type counts as a time off task: users cannot log timesheets on it by hand, and it is not offered when they record their timesheets.
