from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class LibraryCategory(models.Model):
    _name = 'library.category'
    _description = 'Library Category'
    _parent_name = 'parent_id'
    _rec_name = 'complete_name'
    _order = 'sequence, complete_name'

    name = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    parent_id = fields.Many2one('library.category', string='Parent Category', index=True, ondelete='cascade')
    child_ids = fields.One2many('library.category', 'parent_id', string='Child Categories')
    complete_name = fields.Char('Complete Name', compute='_compute_complete_name', store=True)
    book_ids = fields.One2many('library.book', 'category_id', string='Books')
    book_count = fields.Integer(compute='_compute_book_count', store=True)

    @api.depends('name', 'parent_id.complete_name')
    def _compute_complete_name(self):
        for category in self:
            if category.parent_id:
                category.complete_name = '%s / %s' % (category.parent_id.complete_name, category.name)
            else:
                category.complete_name = category.name

    @api.depends('book_ids')
    def _compute_book_count(self):
        for category in self:
            category.book_count = len(category.book_ids)

    @api.constrains('parent_id')
    def _check_hierarchy(self):
        for category in self:
            if not category._check_recursion():
                raise ValidationError(_('You cannot create recursive categories.'))