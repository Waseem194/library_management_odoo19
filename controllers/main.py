from odoo import http
from odoo.http import request


class LibraryLoanXlsxController(http.Controller):

    @http.route('/report/loan_xlsx/<int:report_id>', type='http', auth='user')
    def download_loan_xlsx(self, report_id):
        loans = request.env['library.loan'].browse(report_id)
        if not loans:
            return request.not_found()

        report_model = request.env['report.library_management.loan_xlsx_report']
        file_content = report_model.generate_xlsx_report(loans)

        return request.make_response(
            file_content,
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', f'attachment; filename=Library_Loan_Report_{loans[0].name or "All"}.xlsx')
            ]
        )

    @http.route('/report/loan_xlsx', type='http', auth='user', methods=['GET', 'POST'], csrf=False)
    def download_loan_xlsx_multi(self, **kwargs):
        active_ids = None
        if request.httprequest.method == 'GET':
            active_ids = request.httprequest.args.get('active_ids')
        else:
            # POST fallback
            active_ids = request.httprequest.form.get('active_ids')
            if not active_ids:
                active_ids = request.httprequest.form.getlist('active_ids[]')

        if not active_ids:
            return request.not_found()

        if isinstance(active_ids, str):
            active_ids = [int(x.strip()) for x in active_ids.split(',') if x.strip()]
        elif isinstance(active_ids, list):
            active_ids = [int(x) for x in active_ids if x]

        loans = request.env['library.loan'].browse(active_ids)
        if not loans:
            return request.not_found()

        report_model = request.env['report.library_management.loan_xlsx_report']
        file_content = report_model.generate_xlsx_report(loans)

        return request.make_response(
            file_content,
            headers=[
                ('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'),
                ('Content-Disposition', 'attachment; filename=Library_Loan_Report.xlsx')
            ]
        )