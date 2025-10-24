import time
import re
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException
from concurrent.futures import ThreadPoolExecutor, as_completed

#Setup

def init_driver(driver_path):
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/141 Safari/537.36")
    return webdriver.Chrome(service=Service(driver_path), options=opts)

# Video Link Collection

def get_video_links(topic, driver_path, max_links=120, page_offset=0):
    """Scrape a specific search topic, with page offset for unique results."""
    driver = init_driver(driver_path)
    url = f"https://www.youtube.com/results?search_query={topic}&sp=CAI%3D"  # filters can be changed
    driver.get(url)
    time.sleep(0.5)

    # scroll and change offsets (simulating next pages)
    for _ in range(page_offset):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(0.4)

    urls = set()
    last_count = 0
    same = 0

    while len(urls) < max_links and same < 4:
        soup = BeautifulSoup(driver.page_source, "html.parser")
        new = {
            "https://www.youtube.com" + a["href"]
            for a in soup.select("a#video-title")
            if a.get("href") and "/watch?v=" in a["href"]
        }
        urls |= new
        driver.execute_script("window.scrollBy(0, 2500);")
        time.sleep(0.3)

        if len(urls) == last_count:
            same += 1
        else:
            same = 0
        last_count = len(urls)

    driver.quit()
    return list(urls)[:max_links]


# Helper Functions for cleaning text and formatting

def clean(text): return " ".join(text.split()) if text else ""
def parse_duration(iso):
    if not iso: return 0
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso)
    if not m: return 0
    h, m, s = [int(x) if x else 0 for x in m.groups()]
    return h * 3600 + m * 60 + s

#   Scraping Metadata

def scrape_video(url, driver_path):
    try:
        d = init_driver(driver_path)
        d.get(url)
        time.sleep(0.7)
        s = BeautifulSoup(d.page_source, "html.parser")
        d.quit()

        channel_tag = s.find("ytd-channel-name")
        channel = clean(channel_tag.text) if channel_tag else ""

        views = 0
        for span in s.find_all("span"):
            txt = span.get_text(strip=True)
            if "views" in txt.lower():
                digits = re.sub(r"[^0-9]", "", txt)
                if digits.isdigit():
                    views = int(digits)
                break

        date_tag = s.find("meta", {"itemprop": "datePublished"})
        upload_date = clean(date_tag["content"]) if date_tag else ""

        dur_tag = s.find("meta", {"itemprop": "duration"})
        duration = parse_duration(dur_tag["content"]) if dur_tag else 0

        cat_tag = s.find("meta", {"itemprop": "genre"})
        category = clean(cat_tag["content"]) if cat_tag else ""

        tags_tag = s.find("meta", {"name": "keywords"})
        tags = clean(tags_tag["content"]) if tags_tag else ""

        return {
            "video_id": url.split("v=")[-1].split("&")[0],
            "channel": channel,
            "views": views,
            "upload_date": upload_date,
            "duration_sec": duration,
            "category": category,
            "tags": tags,
            "url": url
        }
    except WebDriverException:
        return None

#Main Scraper

def scrape_youtube_3000(driver_path):
    topics = [
        "music", "gaming", "education", "technology", "news", "sports",
        "food", "travel", "fashion", "reviews", "movies", "science",
        "documentary", "comedy", "history"
    ]
    total_needed = 3000
    collected = set()
    page_offsets = {t: 0 for t in topics}
    per_topic = 150
    results = []


    while len(collected) < total_needed:
        for topic in topics:
            if len(collected) >= total_needed: break
            offset = page_offsets[topic]
            print(f"\nScraping topic '{topic}' (page offset {offset})")
            links = get_video_links(topic, driver_path, max_links=per_topic, page_offset=offset)
            before = len(collected)
            collected.update(links)
            gained = len(collected) - before
            print(f"  → Added {gained} new links (total {len(collected)})")
            page_offsets[topic] += 1  # next time, go deeper into that topic, next page

            if len(collected) >= total_needed:
                break

    links_final = list(collected)[:total_needed]
    print(f"\nTotal links to scrape: {len(links_final)}")

# Scraping

    with ThreadPoolExecutor(max_workers=14) as exe:
        futures = {exe.submit(scrape_video, u, driver_path): u for u in links_final}
        for i, fut in enumerate(as_completed(futures), 1):
            r = fut.result()
            if r: results.append(r)
            if i % 100 == 0:
                print(f"Scraped {i}/{len(links_final)} videos")

    df = pd.DataFrame(results, columns=[
        "video_id", "channel", "views", "upload_date",
        "duration_sec", "category", "tags", "url"
    ])
    df.to_csv("youtube_dataset_2.csv", index=False, encoding="utf-8")
    print(f"\nSaved {len(df)} videos to youtube_dataset.csv\n")
    return df

if __name__ == "__main__":
    driver_path = r"C:\Users\sqwid\Downloads\chromedriver.exe"
    scrape_youtube_3000(driver_path)



