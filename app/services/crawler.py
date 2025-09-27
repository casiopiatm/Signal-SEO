import asyncio
import time
from urllib.parse import urljoin, urlparse
from typing import List, Set, Dict, Any
from playwright.async_api import async_playwright, Page, Browser
from bs4 import BeautifulSoup
from dataclasses import dataclass

@dataclass
class PageData:
    url: str
    title: str
    meta_description: str
    h1_tags: List[str]
    canonical_url: str
    has_schema_markup: bool
    schema_types: List[str]
    load_time_ms: int
    page_size_kb: int
    has_viewport_meta: bool
    total_images: int
    images_without_alt: int
    internal_links: int
    external_links: int
    broken_links: int
    status_code: int
    redirect_chain: List[str]
    word_count: int
    lang: str
    links: List[str]

class PlaywrightCrawler:
    def __init__(self, base_domain: str, max_pages: int = 50, max_depth: int = 3):
        self.base_domain = base_domain
        self.max_pages = max_pages
        self.max_depth = max_depth
        self.visited_urls: Set[str] = set()
        self.pages_data: List[PageData] = []

    def _is_same_domain(self, url: str) -> bool:
        parsed_url = urlparse(url)
        if not parsed_url.netloc:
            return False
        url_domain = parsed_url.netloc.lower()

        # Remove 'www.' prefix for comparison
        if url_domain.startswith('www.'):
            url_domain = url_domain[4:]

        # Extract base domain properly
        if self.base_domain.startswith('http://') or self.base_domain.startswith('https://'):
            base_domain = urlparse(self.base_domain).netloc.lower()
        else:
            base_domain = self.base_domain.lower()

        # Remove 'www.' prefix from base domain too
        if base_domain.startswith('www.'):
            base_domain = base_domain[4:]

        # Handle empty base domain case
        if not base_domain:
            return False

        return url_domain == base_domain or url_domain.endswith('.' + base_domain)

    async def _extract_page_data(self, page: Page, url: str, start_time: float) -> PageData:
        content = await page.content()
        soup = BeautifulSoup(content, 'html.parser')

        load_time_ms = int((time.time() - start_time) * 1000)
        page_size_kb = len(content) // 1024

        title = soup.find('title')
        title_text = title.get_text(strip=True) if title else ""

        meta_desc = soup.find('meta', attrs={'name': 'description'})
        meta_description = meta_desc.get('content', '') if meta_desc else ""

        h1_tags = [h1.get_text(strip=True) for h1 in soup.find_all('h1')]

        canonical = soup.find('link', attrs={'rel': 'canonical'})
        canonical_url = canonical.get('href', '') if canonical else ""

        schema_scripts = soup.find_all('script', attrs={'type': 'application/ld+json'})
        has_schema_markup = len(schema_scripts) > 0
        schema_types = []

        viewport_meta = soup.find('meta', attrs={'name': 'viewport'})
        has_viewport_meta = viewport_meta is not None

        images = soup.find_all('img')
        total_images = len(images)
        images_without_alt = sum(1 for img in images if not img.get('alt'))

        links = soup.find_all('a', href=True)
        all_links = []
        internal_links = 0
        external_links = 0

        for link in links:
            href = link.get('href', '')
            absolute_url = urljoin(url, href)
            if self._is_same_domain(absolute_url):
                internal_links += 1
                all_links.append(absolute_url)
            else:
                external_links += 1

        text_content = soup.get_text(separator=' ', strip=True)
        word_count = len(text_content.split())

        html_tag = soup.find('html')
        lang = html_tag.get('lang', '') if html_tag else ""

        return PageData(
            url=url,
            title=title_text,
            meta_description=meta_description,
            h1_tags=h1_tags,
            canonical_url=canonical_url,
            has_schema_markup=has_schema_markup,
            schema_types=schema_types,
            load_time_ms=load_time_ms,
            page_size_kb=page_size_kb,
            has_viewport_meta=has_viewport_meta,
            total_images=total_images,
            images_without_alt=images_without_alt,
            internal_links=internal_links,
            external_links=external_links,
            broken_links=0,
            status_code=200,
            redirect_chain=[],
            word_count=word_count,
            lang=lang,
            links=all_links
        )

    async def crawl_single_page(self, browser: Browser, url: str) -> PageData:
        page = await browser.new_page()
        start_time = time.time()

        try:
            response = await page.goto(url, timeout=30000, wait_until='networkidle')

            status_code = response.status if response else 0

            page_data = await self._extract_page_data(page, url, start_time)
            page_data.status_code = status_code

            return page_data

        except Exception as e:
            print(f"Error crawling {url}: {str(e)}")
            return PageData(
                url=url,
                title="",
                meta_description="",
                h1_tags=[],
                canonical_url="",
                has_schema_markup=False,
                schema_types=[],
                load_time_ms=0,
                page_size_kb=0,
                has_viewport_meta=False,
                total_images=0,
                images_without_alt=0,
                internal_links=0,
                external_links=0,
                broken_links=0,
                status_code=0,
                redirect_chain=[],
                word_count=0,
                lang="",
                links=[]
            )
        finally:
            await page.close()

    async def crawl_website(self, start_url: str) -> List[PageData]:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)

            queue = [(start_url, 0)]
            self.visited_urls = set()
            self.pages_data = []

            while queue and len(self.visited_urls) < self.max_pages:
                url, depth = queue.pop(0)

                if url in self.visited_urls or depth > self.max_depth:
                    continue

                if not self._is_same_domain(url):
                    continue

                self.visited_urls.add(url)

                page_data = await self.crawl_single_page(browser, url)
                self.pages_data.append(page_data)

                if depth < self.max_depth:
                    for link in page_data.links:
                        if link not in self.visited_urls:
                            queue.append((link, depth + 1))

            await browser.close()

            return self.pages_data