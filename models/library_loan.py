from odoo import models, fields, api, _
from datetime import timedelta
from odoo.exceptions import UserError, ValidationError


class LibraryLoan(models.Model):
    _name = 'library.loan'
    _description = 'Library Loan'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'loan_date desc, name desc'

    name = fields.Char(string='Reference', default='New', readonly=True, copy=False)

    book_id = fields.Many2one('library.book', required=True, ondelete='cascade')
    member_id = fields.Many2one('library.member', required=True, ondelete='cascade')
    librarian_id = fields.Many2one('res.users', default=lambda self: self.env.user)

    loan_date = fields.Date(default=fields.Date.today)
    due_date = fields.Date(default=lambda self: fields.Date.today() + timedelta(days=14))
    return_date = fields.Date()

    state = fields.Selection([
        ('draft', 'Draft'),
        ('ongoing', 'Ongoing'),
        ('overdue', 'Overdue'),
        ('returned', 'Returned'),
        ('lost', 'Lost'),
        ('cancelled', 'Cancelled'),
    ], default='draft', tracking=True)

    days_overdue = fields.Integer(compute='_compute_days_overdue', store=True)
    late_fee = fields.Monetary(compute='_compute_late_fee', store=True)
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id', store=True)
    notes = fields.Text()

    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)


    @api.depends('due_date', 'state')
    def _compute_days_overdue(self):
        today = fields.Date.today()
        for loan in self:
            if loan.state in ['ongoing', 'overdue'] and loan.due_date:
                loan.days_overdue = max(0, (today - loan.due_date).days)
            else:
                loan.days_overdue = 0

    @api.depends('days_overdue')
    def _compute_late_fee(self):
        daily_rate = 5.0
        for loan in self:
            loan.late_fee = loan.days_overdue * daily_rate


    @api.constrains('due_date', 'loan_date')
    def _check_dates(self):
        for loan in self:
            if loan.due_date and loan.loan_date and loan.due_date < loan.loan_date:
                raise ValidationError(_('Due date must be greater than or equal to loan date.'))

    @api.ondelete(at_uninstall=False)
    def _prevent_delete_active_loan(self):
        for loan in self:
            if loan.state not in ('draft', 'cancelled'):
                raise UserError(_('You cannot delete a loan that is not in Draft or Cancelled state.'))


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('library.loan') or 'New'
        return super().create(vals_list)


    def action_confirm(self):
        for loan in self:
            if loan.book_id.available_copies <= 0:
                raise UserError(_('Book is not available for borrowing.'))
            loan.write({'state': 'ongoing'})
            if loan.book_id.state != 'borrowed':
                loan.book_id.write({'state': 'borrowed'})

    def action_return(self):
        for loan in self:
            loan.write({
                'state': 'returned',
                'return_date': fields.Date.today(),
            })
            loan.book_id.write({'state': 'available'})

    def action_mark_lost(self):
        for loan in self:
            loan.write({'state': 'lost'})
            loan.book_id.write({'state': 'lost'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_reset_to_draft(self):
        self.write({'state': 'draft'})

    @api.model
    def _cron_check_overdue(self):
        today = fields.Date.today()
        overdue_loans = self.search([
            ('state', 'in', ['ongoing']),
            ('due_date', '<', today)
        ])
        if overdue_loans:
            overdue_loans.write({'state': 'overdue'})
        return True

    def action_export_loan_xlsx(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': f'/report/loan_xlsx/{self.id}',
            'target': 'self',
        }