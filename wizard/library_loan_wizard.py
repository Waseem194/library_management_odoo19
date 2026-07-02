from odoo import models, fields, api, _


class LibraryLoanWizard(models.TransientModel):
    _name = 'library.loan.wizard'
    _description = 'Library Loan Wizard'

    member_id = fields.Many2one('library.member',string='Member',required=True)

    book_ids = fields.Many2many('library.book',string='Books',
        domain="[('is_available', '=', True)]",
        required=True
    )

    due_date = fields.Date(
        string='Due Date',
        default=lambda self: fields.Date.today() + fields.timedelta(days=14),
        required=True
    )

    def action_create_loans(self):
        self.ensure_one()
        if not self.book_ids:
            return False
        created_loans = self.env['library.loan']

        for book in self.book_ids:
            loan = self.env['library.loan'].create({
                'member_id': self.member_id.id,
                'book_id': book.id,
                'due_date': self.due_date,
            })
            loan.action_confirm()
            created_loans |= loan

        return {
            'name': _('Created Loans'),
            'type': 'ir.actions.act_window',
            'res_model': 'library.loan',
            'view_mode': 'list,form',
            'domain': [('id', 'in', created_loans.ids)],
            'target': 'current',
        }