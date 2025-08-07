import asyncio
from bs4 import BeautifulSoup
from playwright.async_api import async_playwright


async def fetch_form_html(url: str) -> str:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=[
            '--disable-blink-features=AutomationControlled'
        ])
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 720},
            java_script_enabled=True
        )
        page = await browser.new_page()
        await page.goto(url, wait_until='domcontentloaded')
        await page.wait_for_load_state("networkidle")
        await page.wait_for_selector("form")
        content = await page.content()

        form_meta = parse_form(content)
        print(form_meta)
        if form_meta and "fields" in form_meta:
            for field in form_meta["fields"]:
                if 'Search by' in field['label']:
                    company_name = input("Enter company name or file number: ")
                    business_id = input("Enter company business id: ")
                    search_content = await fill_and_submit_form(page, company_name=company_name)
                    business_content = await click_business_by_id(page, business_id=business_id)
                    history_items = await click_view_history_button(page)
                    print(history_items)

        await browser.close()
        return content


def parse_form(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    form = soup.find("form")
    if not form:
        raise ValueError("No <form> tag found on the page")

    fields = []
    for inp in form.find_all(["input", "select", "textarea"]):
        field = {
            "tag": inp.name,
            "name": inp.get("name"),
            "type": inp.get("type"),
            "label": None
        }
        # Try to find associated label
        if inp.get("id"):
            label = soup.find("label", {"for": inp["id"]})
            if label:
                field["label"] = label.get_text(strip=True)
        elif inp.get("aria-label"):
            field["label"] = inp.get("aria-label")
        elif inp.get("placeholder"):
            field["label"] = inp.get("placeholder")

        fields.append(field)

    return {
        "action": form.get("action"),
        "method": form.get("method", "get").lower(),
        "fields": fields
    }

async def fill_and_submit_form(page, company_name: str) -> str:
    # Option 1: Locate input by placeholder (most robust)
    input_selector = 'input[placeholder*="name or file number" i]'
    await page.wait_for_selector(input_selector, timeout=5000)
    await page.fill(input_selector, company_name)

    # Option 2: Look for button and click it
    submit_button = await page.query_selector('button[type="submit"], input[type="submit"]')
    if submit_button:
        await submit_button.click()
    else:
        # Fallback: press Enter if no button found
        await page.keyboard.press('Enter')

    # Wait for results to load
    await page.wait_for_load_state("networkidle")
    return await page.content()


async def click_business_by_id(page, business_id: str) -> str:
    # Wait for table to load
    await page.wait_for_selector(".interactive-cell-button", timeout=10000)

    # Get all matching clickable cells
    buttons = await page.query_selector_all(".interactive-cell-button")

    for button in buttons:
        text = await button.inner_text()
        if business_id in text:
            print(f"✅ Found matching business ID: {business_id}. Clicking...")
            await button.click()
            await page.wait_for_load_state("networkidle")
            return await page.content()

    raise Exception(f"❌ Business ID {business_id} not found in table.")


async def click_view_history_button(page) -> list:
    # Step 1: Click the button
    await page.wait_for_selector('button[aria-label="View History"]', timeout=5000)
    print("🕹️ Clicking 'View History' button...")
    await page.click('button[aria-label="View History"]')

    # Step 2: Wait for modal to appear
    await page.wait_for_selector('.history-modal', timeout=10000)
    print("✅ History modal loaded.")

    # Step 3: Get modal HTML content
    modal_html = await page.inner_html('.history-modal')

    # Step 4: Parse history entries
    soup = BeautifulSoup(modal_html, 'html.parser')
    history_items = []

    for wrapper in soup.select('.amendment-wrapper button.title'):
        div = wrapper.find('div')
        if div:
            # Separate text before and after <span>
            span = div.find('span')
            if span:
                date = span.get_text(strip=True)
                if '-' in date:
                    date_split = date.split('-')
                    date = date_split[len(date_split) - 1].strip()
                form_name = div.get_text(strip=True).replace(f" - {date}", "")
                if '-' in form_name:
                    form_name_split = form_name.split('-')
                    form_name = form_name_split[0].strip()
                history_items.append({
                    "form_name": form_name,
                    "date_submitted": date
                })

    print(f"📜 Extracted {len(history_items)} history entries.")
    return history_items

async def main():
    url = "https://bizfileonline.sos.ca.gov/search/business"
    html = await fetch_form_html(url)
    form_meta = parse_form(html)
    print("Generated JSON Schema:\n")
    # print(schema_json)


if __name__ == "__main__":
    asyncio.run(main())
