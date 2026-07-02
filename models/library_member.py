from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LibraryMember(models.Model):
    _name = 'library.member'
    _description = 'Library Member'
    _inherit = ['mail.thread']

    name = fields.Char(required=True, tracking=True)
    card_number = fields.Char(string='Card Number', required=True)
    partner_id = fields.Many2one('res.partner', string='Partner')


    email = fields.Char(related='partner_id.email', store=True, readonly=False)
    phone = fields.Char(related='partner_id.phone', store=True, readonly=False)

    membership_date = fields.Date(default=fields.Date.today)
    membership_state = fields.Selection([
        ('active', 'Active'),
        ('expired', 'Expired'),
    ], default='active', tracking=True)

    image = fields.Image(string="Image")
    max_books_allowed = fields.Integer(default=3, string="Max Books Allowed")


    loan_ids = fields.One2many('library.loan', 'member_id', string='Loans')
    active_loan_count = fields.Integer(compute='_compute_active_loan_count', store=True)

    _sql_constraints = [
        ('card_number_uniq', 'unique(card_number)', 'Card number must be unique!')
    ]

    @api.depends('loan_ids.state')
    def _compute_active_loan_count(self):
        for member in self:
            active_loans = member.loan_ids.filtered(lambda l: l.state in ['ongoing', 'overdue'])
            member.active_loan_count = len(active_loans)

    @api.constrains('max_books_allowed')
    def _check_borrowing_limit(self):
        for member in self:
            if member.active_loan_count > member.max_books_allowed:
                raise ValidationError(
                    _('Member has exceeded the maximum number of books allowed (%s).') % member.max_books_allowed)