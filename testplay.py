import asyncio
from urllib.parse import urlparse, unquote
from playwright.async_api import async_playwright
import pyktok as pyk

proxy_auth = 'swX8Ftc0FQbWwJzj:fWgjhQ3Vfy2XRE0r'
proxy_host = 'geo.iproyal.com:12321'

# Correct proxy config for Playwright
proxy_config = {
    "server": f"http://{proxy_host}",
    "username": proxy_auth.split(':')[0],
    "password": proxy_auth.split(':')[1],
}

pyk.specify_browser("chrome")
async def get_all_hyperlinks_playwright(url, headless):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless, proxy=proxy_config)  # Use proxy for TikTok
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle", timeout=600000)  # Wait for page to fully load

        # Extract all href attributes from <a> elements
        links = await page.eval_on_selector_all("a[href]", "elements => elements.map(el => el.href)")

        await browser.close()
        return links

async def get_trending_hashtags_playwright(headless=False, max_tags=25):
    """Scrape trending hashtags from TikTok Discover using Playwright.

    Returns a list of hashtag strings without the leading '#'.
    """
    discover_url = "https://www.tiktok.com/discover"
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless, proxy=proxy_config)
        page = await browser.new_page()
        await page.goto(discover_url, wait_until="networkidle", timeout=600000)

        # Try to load more content by scrolling a bit
        for _ in range(4):
            await page.mouse.wheel(0, 5000)
            await page.wait_for_timeout(750)

        links = await page.eval_on_selector_all('a[href*="/tag/"]', 'els => els.map(e => e.href)')
        print(f"Found {len(links)} links on the Discover page.")
        await browser.close()

    # Parse tag names from hrefs like .../tag/<tagname>
    seen = set()
    tags = []
    for href in links:
        try:
            path = urlparse(href).path  # e.g., /tag/funny
            parts = [p for p in path.split('/') if p]
            if len(parts) >= 2 and parts[0] == 'tag':
                tag = unquote(parts[1])
                if tag and tag not in seen:
                    seen.add(tag)
                    tags.append(tag)
                    if len(tags) >= max_tags:
                        break
        except Exception:
            continue

    return tags

# Wrapper to run the async function
def fetch_hashtag_video_urls(hashtag, headless=False):
    url = 'https://www.tiktok.com/tag/' + hashtag
    all_links = asyncio.run(get_all_hyperlinks_playwright(url, headless))
    hashtag_links = [h for h in all_links if '/video/' in h]
    return hashtag_links

def collect_hashtag_metadata(hashtag, filename='video_data.csv'):
    urls = fetch_hashtag_video_urls(hashtag)
    data_list = []
    for url in urls:
        try:
            print(f"Processing URL: {url}")
            asyncio.sleep(200)
            data = pyk.alt_get_tiktok_json(url, False, filename.replace("#", "_").replace(" ", "_"), )
            print(f"Saved video data to {filename}")
            print(f"Video data for {url}: {data}")
            data_list.append(data)
        except Exception as e:
            print(f"Error processing {url}: {e}")
    return data_list

def get_trending_hashtags(headless=False, max_tags=25):
    """Synchronous wrapper to fetch trending hashtags from TikTok Discover."""
    return asyncio.run(get_trending_hashtags_playwright(headless=headless, max_tags=max_tags))

if __name__ == "__main__":
    trending = get_trending_hashtags(headless=False, max_tags=20)
    print(f"Found {len(trending)} trending hashtags:")
    for i, tag in enumerate(trending, 1):
        print(f"{i:02d}. #{tag}")

    # Example: collect metadata for the first trending hashtag
    if trending:
        for tag in trending:
            data = collect_hashtag_metadata(tag, f"{tag}_videos.csv")
            print(f"Collected video data for hashtag: {tag}")
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for row in data:
                writer.writerow(row)
