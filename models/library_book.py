from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError

class LibraryBook(models.Model):
    _name = 'library.book'
    _description = 'Library Book'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(required=True, tracking=True)
    isbn = fields.Char()
    description = fields.Html()
    cover = fields.Image()
    book_type = fields.Selection([('paper', 'Paper'), ('ebook', 'Ebook'), ('audio', 'Audio')], default='paper')
    state = fields.Selection([
        ('draft', 'Draft'), ('available', 'Available'),
        ('borrowed', 'Borrowed'), ('lost', 'Lost')
    ], default='draft', tracking=True)

    category_id = fields.Many2one('library.category')
    author_ids = fields.Many2many('library.author')
    tag_ids = fields.Many2many('library.tag')
    publisher_id = fields.Many2one('res.partner')
    publish_date = fields.Date()
    pages = fields.Integer()
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id')
    price = fields.Monetary(string="Price", currency_field="currency_id")

    total_copies = fields.Integer(default=1)
    available_copies = fields.Integer(compute='_compute_available_copies', store=True)
    loan_ids = fields.One2many('library.loan', 'book_id')
    loan_count = fields.Integer(compute='_compute_loan_count')
    is_available = fields.Boolean(compute='_compute_is_available', store=True)

    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)

    _sql_constraints = [('isbn_uniq', 'unique(isbn)', 'ISBN must be unique!')]

    @api.depends('total_copies', 'loan_ids.state')
    def _compute_available_copies(self):
        for book in self:
            active = book.loan_ids.filtered(lambda l: l.state in ['ongoing', 'overdue'])
            book.available_copies = book.total_copies - len(active)

    @api.depends('available_copies')
    def _compute_is_available(self):
        for book in self:
            book.is_available = book.available_copies > 0

    def _compute_loan_count(self):
        for book in self:
            book.loan_count = len(book.loan_ids)

    @api.constrains('total_copies', 'pages', 'price')
    def _check_positive(self):
        for rec in self:
            if rec.total_copies < 0:
                raise ValidationError(_("Total Copies must be positive."))

            if rec.pages < 0:
                raise ValidationError(_("Pages must be positive."))

            if rec.price < 0:
                raise ValidationError(_("Price must be positive."))



    def copy(self, default=None):
        default = dict(default or {})
        default['name'] = _("%s (copy)") % self.name
        return super().copy(default)

    @api.depends('name', 'isbn')
    def _compute_display_name(self):
        for rec in self:
            if rec.isbn:
                rec.display_name = f"{rec.name} [{rec.isbn}]"
            else:
                rec.display_name = rec.name

    def action_make_available(self):
        for rec in self:
            rec.state = "available"

    def action_view_loans(self):
        self.ensure_one()

        return {
            "type": "ir.actions.act_window",
            "name": _("Loans"),
            "res_model": "library.loan",
            "view_mode": "list,form",
            "domain": [("book_id", "=", self.id)],
            "context": {
                "default_book_id": self.id,
            },
        }