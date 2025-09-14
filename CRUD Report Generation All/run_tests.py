import subprocess
import sys
import os
from pathlib import Path


def run_tests():
    """
    Main function to orchestrate the test execution pipeline.
    Handles dependency installation, browser setup, test execution, and report generation.
    """
    
    print("=" * 60)
    print("ROLE MANAGEMENT CRUD TEST AUTOMATION")
    print("=" * 60)
    print("\nInstalling dependencies...")

    # Install required Python packages from requirements.txt
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True, text=True)
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        print("Please run: pip install -r requirements.txt")
    
    print("\nInstalling Playwright browsers...")
    # Download and install Chromium browser for Playwright automation
    try:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                      check=True, capture_output=True, text=True)
        print("✓ Playwright browsers installed")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install Playwright browsers: {e}")
        print("Please run: playwright install chromium")
    
    # Display test suite information
    print("\n" + "=" * 60)
    print("Running CRUD Test Cases:")
    print("1. CREATE - Create a new role with permissions")
    print("2. READ   - Search and verify the role exists")
    print("3. UPDATE - Modify role permissions")
    print("4. DELETE - Remove the role from system")
    print("=" * 60 + "\n")

    # Execute pytest with HTML and XML report generation
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", "test_role_crud.py", 
                               "--junit-xml=test_report.xml",
                               "--html=test_report.html",
                               "--self-contained-html",
                               "-v"], 
                              capture_output=False, text=True)
        
        print("\n" + "=" * 60)
        print("TEST EXECUTION COMPLETED")
        print("=" * 60)

        # Check which report files were successfully generated
        reports_generated = []
        if Path("test_report.xml").exists():
            reports_generated.append("✓ XML Report: test_report.xml")
        if Path("test_report.html").exists():
            reports_generated.append("✓ HTML Report: test_report.html")
        if Path("test_report.pdf").exists():
            reports_generated.append("✓ PDF Report: test_report.pdf")
        
        if reports_generated:
            print("\nGenerated Reports:")
            for report in reports_generated:
                print(f"  {report}")
        
        return result.returncode
        
    except Exception as e:
        print(f"\n✗ Test execution failed: {e}")
        return 1


if __name__ == "__main__":
    # Entry point: Execute tests and exit with appropriate status code
    sys.exit(run_tests())

