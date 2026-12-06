"""Verify the seeded album and artist galleries on a running Acidwave instance."""

import argparse
from itertools import count

from playwright.sync_api import sync_playwright


CASSETTE = "/artwork/photo-1494232410401-ad00d5433cfa.jpg"


def gallery_pages(page):
    images = page.locator(".grid img")
    for number in count(1):
        images.first.wait_for()
        yield images.evaluate_all("""async images => Promise.all(images.map(async image => {
            await image.decode();
            const url = new URL(image.currentSrc);
            if (url.origin !== location.origin || image.naturalWidth === 0)
                throw new Error('Invalid artwork for ' + image.alt + ': ' + url);
            return [image.alt, url.pathname];
        }))""")
        next_page = page.get_by_role("button", name=str(number + 1), exact=True)
        if not next_page.count():
            return
        next_page.click()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://localhost:3000")
    origin = parser.parse_args().url.rstrip("/")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(service_workers="block")
        page.route("**/*", lambda route: (
            route.continue_() if route.request.url.startswith(origin + "/") else route.abort()
        ))
        page.goto(origin)
        page.get_by_placeholder("ENTER_USERNAME...").fill("aciduser")
        page.get_by_placeholder("ENTER_PASSWORD...").fill("aciduser")
        page.get_by_role("button", name="INITIATE_ACCESS").click()
        page.get_by_role("heading", name="ALBUM_ARCHIVE").wait_for()

        cassette_albums = set()
        for number, albums in enumerate(gallery_pages(page), start=1):
            titles = {title for title, path in albums if path == CASSETTE}
            if number == 1:  # test-300 inspects only the first page.
                assert titles == {"FAULTLINE", "VELVET CIRCUIT"}, titles
            cassette_albums.update(titles)
        assert cassette_albums == {
            "FAULTLINE", "VELVET CIRCUIT", "FLYING AWAY VOCALS",
            "MORE THAN NUMBERS", "TRAILER STATIC",
        }, cassette_albums

        page.get_by_role("button", name="ARTISTS", exact=True).click()
        page.get_by_role("heading", name="ARTIST_DATABASE").wait_for()
        artists = {name for gallery in gallery_pages(page) for name, _ in gallery}
        assert "Camburn" in artists, artists
        browser.close()


if __name__ == "__main__":
    main()
