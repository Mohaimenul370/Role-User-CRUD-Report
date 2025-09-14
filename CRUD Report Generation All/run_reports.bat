@echo off
echo ================================================
echo    CRUD Test Report Generator
echo ================================================
echo.
echo Installing required packages...
pip install pandas openpyxl reportlab matplotlib seaborn
echo.
echo Generating comprehensive test reports...
python generate_reports.py
echo.
echo Opening generated reports...
if exist "test_report_detailed.html" start test_report_detailed.html
if exist "test_report_detailed.pdf" start test_report_detailed.pdf
if exist "test_report_detailed.xlsx" start test_report_detailed.xlsx
echo.
echo ================================================
echo Reports generated successfully!
echo ================================================
pause