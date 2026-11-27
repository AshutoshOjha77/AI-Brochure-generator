from bs4 import BeautifulSoup
import httpx
from urllib.parse import urljoin

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}

async def fetch_website_contents(url: str) -> str:
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
        response = await client.get(url)
    soup = BeautifulSoup(response.content, "html.parser")
    title = soup.title.string if soup.title else "No title found"
    if soup.body:
        for irrelevant in soup.body(["script", "style", "img", "input"]):
            irrelevant.decompose()
        text = soup.body.get_text(separator="\n", strip=True)
    else:
        text = ""
    return (title + "\n\n" + text)[:2_000]

async def fetch_website_links(url: str) -> list[str]:
    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
        response = await client.get(url)
    soup = BeautifulSoup(response.content, "html.parser")
    links = [urljoin(url, link.get("href")) for link in soup.find_all("a") if link.get("href")]
    return [link for link in links if link.startswith(("http://", "https://"))]
