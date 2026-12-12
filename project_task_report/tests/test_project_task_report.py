# Copyright 2026 Jarsa (http://www.jarsa.com.mx)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestProjectTaskReport(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.stage_new = cls.env["project.task.type"].create({"name": "Report New"})
        cls.stage_done = cls.env["project.task.type"].create({"name": "Report Done"})
        cls.project = cls.env["project.project"].create(
            {
                "name": "Report Project",
                "label_tasks": "Ticket",
                "type_ids": [(6, 0, (cls.stage_new | cls.stage_done).ids)],
            }
        )
        cls.user = cls.env["res.users"].create(
            {"name": "Report Assignee", "login": "report_assignee"}
        )
        cls.task = cls.env["project.task"].create(
            {
                "name": "Report Task",
                "project_id": cls.project.id,
                "stage_id": cls.stage_new.id,
                "user_ids": [(6, 0, cls.user.ids)],
                "description": "<p>Report description</p>",
            }
        )

    def _render(self, report_ref):
        return (
            self.env["ir.actions.report"]
            ._render_qweb_html(report_ref, self.task.ids)[0]
            .decode()
        )

    def test_task_report(self):
        html = self._render("project_task_report.report_project_task_action")
        self.assertIn("Ticket", html)
        self.assertIn("Report Task", html)
        self.assertIn("Report Project", html)
        self.assertIn("Report Assignee", html)
        self.assertIn("Report description", html)

    def test_task_chatter_report(self):
        self.task.message_post(body="Report chatter note", subject="Report subject")
        self.task.stage_id = self.stage_done
        self.env.flush_all()
        self.env.cr.precommit.run()
        html = self._render("project_task_report.report_project_task_chatter_action")
        self.assertIn("Report Task", html)
        self.assertIn("Report chatter note", html)
        self.assertIn("Report subject", html)
        # Stage change: tracking message with its subtype, old and new values
        self.assertIn("Stage Changed", html)
        self.assertIn("Report New", html)
        self.assertIn("Report Done", html)
