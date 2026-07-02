from odoo import models, http
import xlsxwriter
import io


class LibraryLoanXlsxReport(models.AbstractModel):
    _name = 'report.library_management.loan_xlsx_report'
    _description = 'Library Loan Excel Report'

    def generate_xlsx_report(self, loans):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        sheet = workbook.add_worksheet('Library Loans Report')


        header_format = workbook.add_format({
            'bold': True, 'bg_color': '#4F81BD', 'font_color': 'white',
            'border': 1, 'align': 'center', 'valign': 'vcenter'
        })
        row_format = workbook.add_format({'border': 1})
        date_format = workbook.add_format({'num_format': 'yyyy-mm-dd', 'border': 1})
        money_format = workbook.add_format({'num_format': '#,##0.00', 'border': 1})
        overdue_format = workbook.add_format({'bg_color': '#FFCCCC', 'border': 1})


        headers = [
            'Loan Ref', 'Book Title', 'Member', 'Librarian',
            'Loan Date', 'Due Date', 'Return Date', 'State',
            'Days Overdue', 'Late Fee'
        ]

        for col, header in enumerate(headers):
            sheet.write(0, col, header, header_format)
            sheet.set_column(col, col, 22)


        row = 1
        for loan in loans:
            fmt = overdue_format if loan.state == 'overdue' else row_format

            sheet.write(row, 0, loan.name or '', fmt)
            sheet.write(row, 1, loan.book_id.display_name or '', fmt)
            sheet.write(row, 2, loan.member_id.name or '', fmt)
            sheet.write(row, 3, loan.librarian_id.name or '', fmt)
            sheet.write(row, 4, loan.loan_date.strftime('%Y-%m-%d') if loan.loan_date else '', date_format)
            sheet.write(row, 5, loan.due_date.strftime('%Y-%m-%d') if loan.due_date else '', date_format)
            sheet.write(row, 6, loan.return_date.strftime('%Y-%m-%d') if loan.return_date else '', date_format)
            sheet.write(row, 7, loan.state or '', fmt)
            sheet.write(row, 8, loan.days_overdue or 0, fmt)
            sheet.write(row, 9, float(loan.late_fee or 0.0), money_format)
            row += 1


        if row > 1:
            sheet.write(row, 0, 'TOTAL', header_format)
            sheet.write(row, 8, f'=SUM(I2:I{row})', header_format)
            sheet.write(row, 9, f'=SUM(J2:J{row})', money_format)

        workbook.close()
        output.seek(0)
        return output.read()