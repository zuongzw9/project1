"""Optional browser smoke test using Playwright and a synthetic local archive."""
import json
import os
import shutil

from playwright.sync_api import sync_playwright


def check(page, width):
    page.set_viewport_size({"width": width, "height": 850})
    page.goto("http://127.0.0.1:" + os.getenv("PORTAL_PORT", "8080"))
    page.set_default_timeout(5000)
    records = [
        {"key": str(i), "channelId": "100", "schemaVersion": 1, "sortTime": 1700000000000+i,
         "messageType": kind, "content": {"text": "Test"}}
        for i, kind in enumerate(["GIFTREPLY", "AUDIO_GIFT_REPLY", "TEXT", "LIVEPUSH"])
    ]
    content = "\n".join(map(json.dumps, records)).encode()
    page.get_by_label("Tệp Yaya").set_input_files(
        {"name": "sample.jsonl", "mimeType": "application/json", "buffer": content})
    page.get_by_text("4 kết quả", exact=True).wait_for()
    page.get_by_role("button", name="Phản hồi quà").click()
    page.get_by_text("2 kết quả", exact=True).wait_for()
    for tab, marker in [("Livestream", "Livestream công khai"), ("Phòng riêng", "Mở dữ liệu phòng"),
                        ("Ghi chép", "Nhập thủ công"), ("Kho tin nhắn", "2 kết quả")]:
        page.get_by_role("navigation").get_by_text(tab, exact=True).click()
        page.get_by_text(marker).first.wait_for()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, tab)
    print(width, "PASS")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=shutil.which("chromium"))
        for size in [390, 1280]:
            check(browser.new_page(), size)
        browser.close()
