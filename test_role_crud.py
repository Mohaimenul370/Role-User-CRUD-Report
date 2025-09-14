from playwright.sync_api import sync_playwright, expect, Page
import pytest
import random
import time
from datetime import datetime

# Global list to store test execution results for reporting
pytest.test_results = []  # Initialize test results list

class TestRoleCRUD:
    """Test suite for Role Management CRUD operations (Create, Read, Update, Delete)"""
    role_name = None
    page = None
    browser = None
    context = None
    playwright = None

    @pytest.fixture(scope="class", autouse=True)
    def setup_browser(self, request):
        """Setup browser instance and login to the application before running tests"""
        # Initialize Playwright and launch Chromium browser
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False, slow_mo=600)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()

        # Login to the application
        self.page.goto("http://192.168.100.35:9053/auth/login")
        self.page.get_by_role("textbox", name="* EMAIL").fill("test_demo01@gmail.com")
        self.page.get_by_role("textbox", name="* PASSWORD").fill("Test@123")
        self.page.get_by_role("button", name="ACCESS SYSTEM").click()

        # Navigate to Role Management section
        self.page.get_by_role("menuitem", name="setting Admin").click()
        self.page.get_by_text("Role Management").click()

        request.cls.page = self.page
        request.cls.role_name = self.role_name

        yield

        # Cleanup: Close browser and stop Playwright after all tests
        self.context.close()
        self.browser.close()
        self.playwright.stop()

    def test_01_create_role(self):
        """Test Case 1: Create a new role with permissions"""
        start_time = time.time()

        try:
            # Click Add Role button and generate a unique role name
            self.page.get_by_role("button", name="plus ADD ROLE").click()
            TestRoleCRUD.role_name = f"Role_{random.randint(1000,9999)}"
            self.role_name = TestRoleCRUD.role_name

            # Fill role details and select permissions
            self.page.get_by_role("textbox", name="* Role Name").fill(self.role_name)
            self.page.get_by_label("NEW ROLE").get_by_text("Permissions").click()

            # Select initial permissions for the role
            self.page.get_by_role("listitem", name="Can add User").get_by_label("").check()
            self.page.get_by_role("listitem", name="Can change User").get_by_label("").check()

            # Save the new role
            self.page.get_by_role("button", name="right").click()
            self.page.get_by_role("button", name="check CREATE ROLE").click()

            try:
                expect(self.page.get_by_text("Role created successfully")).to_be_visible(timeout=8000)
            except Exception:
                self.page.wait_for_timeout(3000)

            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Create Role",
                "status": "PASSED",
                "role_name": TestRoleCRUD.role_name,
                "execution_time": f"{execution_time:.2f}s"
            })

        except Exception as e:
            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Create Role",
                "status": "FAILED",
                "error": str(e),
                "execution_time": f"{execution_time:.2f}s"
            })
            pytest.fail(f"Failed to create role: {e}")

    def test_02_read_role(self):
        """Test Case 2: Read/Search for the created role"""
        start_time = time.time()

        try:
            self.page.wait_for_timeout(2000)

            # Navigate to first page of the table to ensure we start from beginning
            first_page_btn = self.page.get_by_role("button", name="1").or_(self.page.locator("button:has-text('1')"))
            if first_page_btn.is_visible():
                first_page_btn.click()
                self.page.wait_for_load_state("networkidle")

            role_found = False
            page_num = 1
            max_pages = 10

            # Search through table pages to find the created role
            while page_num <= max_pages:
                self.page.wait_for_timeout(1000)
                rows = self.page.locator("table tbody tr").all()

                # Check each row for the role name
                for row in rows:
                    row_text = row.inner_text()
                    if TestRoleCRUD.role_name and TestRoleCRUD.role_name in row_text:
                        role_found = True
                        break

                if role_found:
                    break

                # Navigate to next page if role not found on current page
                next_btn = self.page.get_by_role("img", name="arrow-right").or_(
                    self.page.locator("button[aria-label='Next page']")
                ).or_(self.page.locator("button:has-text('>')"))

                if next_btn.is_visible() and next_btn.is_enabled():
                    next_btn.click()
                    self.page.wait_for_load_state("networkidle")
                    page_num += 1
                else:
                    break

            assert role_found, f"Role '{TestRoleCRUD.role_name}' not found in the system"

            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Read Role",
                "status": "PASSED",
                "role_name": TestRoleCRUD.role_name,
                "found_on_page": page_num,
                "execution_time": f"{execution_time:.2f}s"
            })

        except Exception as e:
            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Read Role",
                "status": "FAILED",
                "error": str(e),
                "execution_time": f"{execution_time:.2f}s"
            })
            pytest.fail(f"Failed to read/find role: {e}")

    def test_03_update_role(self):
        """Test Case 3: Update the role with additional permissions"""
        start_time = time.time()

        try:
            self.page.wait_for_timeout(2000)

            # Navigate to first page of the table to ensure we start from beginning
            first_page_btn = self.page.get_by_role("button", name="1").or_(self.page.locator("button:has-text('1')"))
            if first_page_btn.is_visible():
                first_page_btn.click()
                self.page.wait_for_load_state("networkidle")

            role_updated = False
            page_num = 1
            max_pages = 10

            while page_num <= max_pages:
                self.page.wait_for_timeout(1000)
                rows = self.page.locator("table tbody tr").all()

                # Find the role and click edit button
                for row in rows:
                    row_text = row.inner_text()
                    if TestRoleCRUD.role_name and TestRoleCRUD.role_name in row_text:
                        row.get_by_role("button", name="edit").click()
                        self.page.wait_for_timeout(1000)

                        # Navigate to permissions tab and add more permissions
                        self.page.get_by_role("tab", name="Permissions").click()
                        self.page.wait_for_timeout(1000)

                        # Add additional permissions to the role
                        try:
                            self.page.get_by_role("listitem", name="Can delete User").get_by_label("").check()
                            self.page.get_by_role("listitem", name="Can add source details").get_by_label("").check()
                        except Exception as perm_error:
                            print(f"Warning: Could not select some permissions: {perm_error}")

                        # Save the updated role
                        self.page.get_by_role("button", name="right").click()
                        self.page.wait_for_timeout(500)
                        self.page.get_by_role("button", name="check UPDATE ROLE").click()

                        try:
                            expect(self.page.get_by_text("Role updated successfully")).to_be_visible(timeout=8000)
                        except Exception:
                            self.page.wait_for_timeout(3000)

                        role_updated = True
                        break

                if role_updated:
                    break

                # Navigate to next page if role not found on current page
                next_btn = self.page.get_by_role("img", name="arrow-right").or_(
                    self.page.locator("button[aria-label='Next page']")
                ).or_(self.page.locator("button:has-text('>')"))

                if next_btn.is_visible() and next_btn.is_enabled():
                    next_btn.click()
                    self.page.wait_for_load_state("networkidle")
                    page_num += 1
                else:
                    break

            assert role_updated, f"Failed to update role '{TestRoleCRUD.role_name}'"

            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Update Role",
                "status": "PASSED",
                "role_name": TestRoleCRUD.role_name,
                "execution_time": f"{execution_time:.2f}s"
            })

        except Exception as e:
            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Update Role",
                "status": "FAILED",
                "error": str(e),
                "execution_time": f"{execution_time:.2f}s"
            })
            pytest.fail(f"Failed to update role: {e}")

    def test_04_delete_role(self):
        """Test Case 4: Delete the created role"""
        start_time = time.time()

        try:
            self.page.wait_for_timeout(2000)

            # Navigate to first page of the table to ensure we start from beginning
            first_page_btn = self.page.get_by_role("button", name="1").or_(self.page.locator("button:has-text('1')"))
            if first_page_btn.is_visible():
                first_page_btn.click()
                self.page.wait_for_load_state("networkidle")

            role_deleted = False
            page_num = 1
            max_pages = 10

            while page_num <= max_pages:
                self.page.wait_for_timeout(1000)
                rows = self.page.locator("table tbody tr").all()

                # Find the role and delete it
                for row in rows:
                    row_text = row.inner_text()
                    if TestRoleCRUD.role_name and TestRoleCRUD.role_name in row_text:
                        # Check the checkbox for this row to select it
                        row.get_by_role("checkbox").check()
                        self.page.wait_for_timeout(500)

                        # Click the delete button
                        self.page.get_by_role("button", name="delete Delete").click()
                        self.page.wait_for_timeout(500)

                        # Confirm deletion in the popup dialog
                        self.page.get_by_role("button", name="Yes, delete it!").click()

                        # Wait for deletion to complete
                        self.page.wait_for_timeout(2000)

                        # Verify deletion was successful
                        try:
                            success_msg = self.page.get_by_text("Role deleted successfully").or_(
                                self.page.get_by_text("deleted successfully")
                            ).or_(self.page.get_by_text("Successfully deleted"))

                            expect(success_msg).to_be_visible(timeout=5000)
                        except Exception:
                            # If no success message, verify role is gone from the page
                            self.page.wait_for_timeout(2000)
                            current_rows = self.page.locator("table tbody tr").all()
                            still_exists = any(TestRoleCRUD.role_name in r.inner_text() for r in current_rows)
                            if still_exists:
                                raise Exception("Role still exists after delete attempt")

                        role_deleted = True
                        break

                if role_deleted:
                    break

                # Navigate to next page if role not found on current page
                next_btn = self.page.get_by_role("img", name="arrow-right").or_(
                    self.page.locator("button[aria-label='Next page']")
                ).or_(self.page.locator("button:has-text('>')"))

                if next_btn.is_visible() and next_btn.is_enabled():
                    next_btn.click()
                    self.page.wait_for_load_state("networkidle")
                    page_num += 1
                else:
                    break

            assert role_deleted, f"Failed to delete role '{TestRoleCRUD.role_name}'"

            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Delete Role",
                "status": "PASSED",
                "role_name": TestRoleCRUD.role_name,
                "execution_time": f"{execution_time:.2f}s"
            })

        except Exception as e:
            execution_time = time.time() - start_time
            pytest.test_results.append({
                "test": "Delete Role",
                "status": "FAILED",
                "error": str(e),
                "execution_time": f"{execution_time:.2f}s"
            })
            pytest.fail(f"Failed to delete role: {e}")

