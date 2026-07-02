{
    'name': "Library Management",
    'summary': "Manage Library Easily",
    'category': "Student Library",
    'description': "Efficiently manage the entire facility in the Library.",
    'sequence': -1,
    'author': "Waseem",
    'depends': ['base', 'mail', 'web', 'website'],
    'version': '19.0.1.0.0',
    'data': [
        "security/ir.model.access.csv",
        "security/library_security_groups.xml",
        "security/library_security_rules.xml",

        "report/library_loan_report.xml",

        "views/library_book_views.xml",
        "views/library_author_views.xml",
        "views/library_category_views.xml",
        "views/library_loan_views.xml",
        "views/library_member_views.xml",
        "views/library_tag_views.xml",
        "views/library_menus.xml",

        "report/report_loan_receipt.xml",
        "report/library_loan_xlsx_report.xml",
        "report/server_action_pdf_report.xml",
        "report/server_action_xlsx_report.xml",

        "actions/server_action.xml",
        "actions/library_cron.xml",
    ],
    'controllers': [
        'controllers/main',
    ],
    'assets': {},
    'installable': True,
    'application': True,
}
