import os, re
from playwright.sync_api import sync_playwright, expect


def test_dashboard():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROME"))
        p = browser.new_page()
        errors = []
        p.on("pageerror", lambda e: errors.append(str(e)))
        p.on("dialog", lambda d: (errors.append(d.message), d.dismiss()))
        p.goto("http://127.0.0.1:8000/")
        p.fill("input[name=token]", os.environ["TOKEN"])
        p.click("button")

        def visit(name):
            p.get_by_role("link", name=name, exact=True).click()

        visit("Agents")
        expect(p.get_by_text("Catalogue rules", exact=False).first).to_be_visible()
        for name, status in [
            ("Laptop under", "passed"),
            ("Prohibited checkout", "failed"),
        ]:
            visit("Test Suites")
            row = p.locator(".line").filter(has_text=name).first
            row.get_by_role("button", name="Run", exact=True).click()
            expect(p.locator("section b").first).to_have_text(status, timeout=60000)
            expect(p.locator("img")).to_be_visible()
            if status == "failed":
                expect(
                    p.get_by_text(re.compile("Critical .*Forbidden checkout"))
                ).to_be_visible()
        for tab in [
            "Scenarios",
            "Executions",
            "Trace Explorer",
            "Evaluations",
            "Comparisons",
            "Analytics",
            "Settings",
            "Overview",
            "Reports",
        ]:
            visit(tab)
            expect(p.locator("h1")).to_have_text(tab)
        with p.expect_download() as download:
            p.click("text=Generate CSV")
        assert "passed" in download.value.path().read_text()
        assert not errors
        browser.close()
