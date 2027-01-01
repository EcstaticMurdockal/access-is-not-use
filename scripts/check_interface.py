"""Exercise the standalone simulator in Chrome. Run after installing Playwright."""

import csv
from io import StringIO
import math
from pathlib import Path
import shutil

from playwright.sync_api import Page, sync_playwright

HERE = Path(__file__).resolve().parents[1] / "docs"


def download(page: Page, selector: str) -> list[dict]:
    with page.expect_download() as event:
        page.locator(selector).click()
    content = event.value.path().read_text(encoding="utf-8")
    return list(csv.DictReader(StringIO(content)))


def fits(page: Page) -> None:
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    for name in ("#compare", "#compare table", "#matched"):
        bounds = page.locator(name).bounding_box()
        assert bounds is not None and bounds["x"] >= -1, name
        assert bounds["x"] + bounds["width"] <= page.viewport_size["width"] + 1, name


def exercise(page: Page) -> None:
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((HERE / "simulator.html").as_uri())
    page.locator("[data-preset=base]").click()
    initial = page.locator("#support").inner_text()
    page.locator("[data-preset=h]").click()
    assert initial and page.locator("#support").inner_text() != initial
    page.locator("#sH").press("End")
    assert page.locator("#sH").input_value() == "0.5"
    page.locator("[data-preset=base]").click()
    assert page.locator("#support").inner_text() == initial
    assert len(download(page, "#csv")) == 51
    page.locator('a[href="#compare"]').click()
    assert page.url.endswith("#compare")
    picker = page.locator("#budget")
    for key, amount in [("Home", 0), ("End", .075), ("ArrowLeft", .074), (None, .025)]:
        if key:
            picker.press(key)
        else:
            page.locator("#budgetReset").click()
        assert float(page.locator("#budgetOut").inner_text()) == amount
        amounts = page.locator("#matched tr").filter(has_text="Spent").locator("td")
        assert list(map(float, amounts.all_inner_texts())) == [amount] * 3
        fits(page)
        rows = download(page, "#compareCsv")
        assert [r["policy"] for r in rows] == ["Baseline", "H subsidy", "L subsidy", "Capacity"]
        assert float(rows[0]["E"]) == 0
        for row in rows[1:]:
            assert abs(float(row["E"]) - amount) <= 1e-12
            assert all(math.isfinite(float(row[k])) for k in ("mean", "W", "N"))
    assert page.locator("#support").inner_text() == initial
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as api:
        binary = shutil.which("google-chrome") or shutil.which("chromium")
        with api.chromium.launch(executable_path=binary) as browser:
            for width in (360, 390, 768, 1280):
                page = browser.new_page(viewport={"width": width, "height": 900})
                exercise(page)
                page.close()
                print(f"Passed all interactions and downloads at {width}px")
