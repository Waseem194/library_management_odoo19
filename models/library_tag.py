from odoo import models, fields

class LibraryTag(models.Model):
    _name = 'library.tag'
    _description = 'Library Tag'

    name = fields.Char(required=True)
    color = fields.Integer(string='Color Index')
    book_ids = fields.Many2many('library.book', string='Books')

    _sql_constraints = [
        ('name_uniq', 'unique (name)', 'Tag name must be unique!')
    ]