#!/usr/bin/env python3
import argparse
import asyncio
from playwright.async_api import async_playwright


async def main():
    # 1. Set up the CLI argument parser
    parser = argparse.ArgumentParser(
        description="Quickly extract links from a webpage based on CSS selectors or classes."
    )
    parser.add_argument("url", help="The target website URL to crawl")
    parser.add_argument(
        "selector",
        help="CSS selector or class name to target (e.g., '.nav-link', 'a.menu', or '.sidebar a')",
    )

    args = parser.parse_args()

    # 2. Smart selector parsing
    # If the user passed just a class name without a dot, auto-prepend it.
    # If it already looks like a complex CSS selector, leave it as is.
    selector = args.selector
    if (
        not any(char in selector for char in [" ", ">", "[", ":", "a"])
        and not selector.startswith(".")
    ):
        selector = f".{selector}"

    # 3. Run Playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            # Go to the URL and wait until the network is idle
            await page.goto(args.url, wait_until="networkidle")

            # Extract the 'href' attribute from all matching elements
            # Note: evaluate_all handles filtering if the element isn't an 'a' tag
            links = await page.locator(selector).evaluate_all(
                """elements => elements
                    .map(el => el.tagName === 'A' ? el.href : el.querySelector('a')?.href)
                    .filter(href => href)"""
            )

            # Print one per line
            for link in links:
                print(link)

        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
        finally:
            await browser.close()


def cli():
    asyncio.run(main())


if __name__ == "__main__":
    cli()
