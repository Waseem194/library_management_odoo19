from odoo import models, fields, api

class LibraryAuthor(models.Model):
    _name = 'library.author'
    _description = 'Library Author'
    _inherit = ['mail.thread']

    name = fields.Char(required=True, tracking=True)
    biography = fields.Text()
    photo = fields.Image()
    birth_date = fields.Date()
    nationality = fields.Selection([
        ('pk', 'Pakistan'), ('us', 'USA'), ('uk', 'UK'), ('in', 'India'), ('other', 'Other')
    ], default='pk')
    email = fields.Char()
    active = fields.Boolean(default=True)
    book_ids = fields.Many2many('library.book', string='Books')
    book_count = fields.Integer(compute='_compute_book_count', store=True)

    @api.depends('book_ids')
    def _compute_book_count(self):
        for author in self:
            author.book_count = len(author.book_ids)