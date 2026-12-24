import re
import html
import socket
import ipaddress
import requests
import trafilatura

from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
from readability import Document

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_tavily import TavilySearch


# ==============================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==============================================

load_dotenv()


# ==============================================
# 2. INITIALIZE TAVILY SEARCH
# ==============================================

tavily = TavilySearch(
    max_results=5,
    topic="general"
)


# ==============================================
# 3. COMMON TEXT CLEANING FUNCTION
# ==============================================

def clean_text(text: str) -> str:
    """
    Clean raw text using Regex.

    Preserves punctuation, URLs and paragraph structure
    while removing unwanted characters and extra spaces.
    """

    if not text:
        return ""

    # Decode HTML entities
    text = html.unescape(text)

    # Remove unwanted control characters
    text = re.sub(
        r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]',
        '',
        text
    )

    # Normalize spaces and tabs
    text = re.sub(r'[ \t]+', ' ', text)

    # Normalize excessive newlines
    text = re.sub(r'\n[ \t]*\n+', '\n\n', text)

    # Remove unnecessary spaces around newlines
    text = re.sub(r' *\n *', '\n', text)

    return text.strip()


# ==============================================
# 4. URL VALIDATION FUNCTION
# ==============================================

def validate_url(url: str) -> bool:
    """
    Validate HTTP/HTTPS URLs.

    Rejects URLs resolving to private, local,
    reserved or otherwise non-global IP addresses.
    """

    try:

        parsed = urlparse(url)

        # Allow only HTTP and HTTPS
        if parsed.scheme not in ("http", "https"):
            return False

        # Check hostname
        if not parsed.hostname:
            return False

        # Reject embedded credentials
        if parsed.username or parsed.password:
            return False

        # Allow standard web ports only
        if parsed.port and parsed.port not in (80, 443):
            return False

        # Resolve hostname
        addresses = socket.getaddrinfo(
            parsed.hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM
        )

        if not addresses:
            return False

        # Reject if any resolved address is non-global
        for address in addresses:

            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False

        return True

    except (ValueError, socket.gaierror, OSError):
        return False


# ==============================================
# 5. TAVILY WEB SEARCH TOOL
# ==============================================

@tool
def web_search(query: str) -> str:
    """
    Search the internet using Tavily and return
    clean, paragraph-wise human-readable results.
    """

    try:

        # Execute Tavily search
        results = tavily.invoke({
            "query": query
        })

        # Extract search results
        search_results = (
            results.get("results", [])
            if isinstance(results, dict)
            else results
        )

        if not search_results:
            return "No relevant search results found."

        formatted_results = []

        for index, result in enumerate(search_results, start=1):

            title = clean_text(
                result.get("title") or "Untitled"
            )

            url = result.get("url") or "Source unavailable"

            content = clean_text(
                result.get("content") or "No description available"
            )

            # Format individual search result
            formatted_result = (
                f"Search Result {index}\n\n"
                f"Title: {title}\n"
                f"Source: {url}\n\n"
                f"Summary:\n{content}\n"
            )

            formatted_results.append(formatted_result)

        # Combine all search results
        output = (
            f"WEB SEARCH REPORT\n\n"
            f"Search Query: {query}\n\n"
            + "\n".join(formatted_results)
        )

        return output[:15000]

    except Exception as e:

        return f"Web search failed: {str(e)}"


# ==============================================
# 6. WEBPAGE FETCHING FUNCTION
# ==============================================

def fetch_webpage(url: str):
    """
    Fetch webpage HTML with redirect validation,
    timeout handling and response-size limitations.
    """

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9"
    }

    current_url = url

    # Handle redirects manually
    for _ in range(5):

        if not validate_url(current_url):
            raise ValueError("Invalid or unsafe URL or redirect.")

        with requests.get(
            current_url,
            headers=headers,
            timeout=(5, 15),
            allow_redirects=False,
            stream=True
        ) as response:

            # Check redirects
            if response.status_code in (301, 302, 303, 307, 308):

                location = response.headers.get("Location")

                if not location:
                    raise ValueError("Redirect destination unavailable.")

                current_url = urljoin(current_url, location)

                continue

            response.raise_for_status()

            # Check content type
            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "text/html" not in content_type:
                raise ValueError("URL does not contain an HTML webpage.")

            # Download with size limit
            max_size = 2 * 1024 * 1024

            content_length = response.headers.get("Content-Length")

            if content_length and int(content_length) > max_size:
                raise ValueError("Webpage exceeds the 2 MB size limit.")

            chunks = []
            total_size = 0

            for chunk in response.iter_content(chunk_size=8192):

                if not chunk:
                    continue

                total_size += len(chunk)

                if total_size > max_size:
                    raise ValueError("Webpage exceeds the 2 MB size limit.")

                chunks.append(chunk)

            encoding = response.encoding or "utf-8"

            html_content = b"".join(chunks).decode(
                encoding,
                errors="replace"
            )

            return html_content, current_url

    raise ValueError("Too many redirects.")


# ==============================================
# 7. WEB SCRAPING TOOL
# ==============================================

@tool
def scrape_url(url: str) -> str:
    """
    Scrape webpage content using Requests, Trafilatura,
    Readability and BeautifulSoup with automatic fallback.

    Returns clean, paragraph-wise human-readable content.
    """

    try:

        # ------------------------------------------
        # STEP 1: VALIDATE URL
        # ------------------------------------------

        if not validate_url(url):

            return "Invalid or unsafe URL. Scraping rejected."

        # ------------------------------------------
        # STEP 2: FETCH WEBPAGE
        # ------------------------------------------

        html_content, final_url = fetch_webpage(url)

        # ------------------------------------------
        # STEP 3: EXTRACT WEBPAGE TITLE
        # ------------------------------------------

        soup = BeautifulSoup(
            html_content,
            "html.parser"
        )

        title = (
            soup.title.get_text(" ", strip=True)
            if soup.title
            else "Untitled Webpage"
        )

        extracted_text = None
        extraction_method = None

        # ------------------------------------------
        # STEP 4: TRAFILATURA EXTRACTION
        # ------------------------------------------

        try:

            extracted = trafilatura.extract(
                html_content,
                include_comments=False,
                include_tables=False,
                include_links=False
            )

            if extracted and len(extracted.strip()) > 200:

                extracted_text = extracted

                extraction_method = "Trafilatura"

        except Exception:
            pass

        # ------------------------------------------
        # STEP 5: READABILITY FALLBACK
        # ------------------------------------------

        if not extracted_text:

            try:

                document = Document(html_content)

                readable_html = document.summary()

                readable_soup = BeautifulSoup(
                    readable_html,
                    "html.parser"
                )

                # Remove unnecessary elements
                for tag in readable_soup([
                    "script",
                    "style",
                    "nav",
                    "footer",
                    "header",
                    "aside",
                    "form"
                ]):
                    tag.decompose()

                paragraphs = [
                    p.get_text(" ", strip=True)
                    for p in readable_soup.find_all("p")
                    if len(p.get_text(strip=True)) > 30
                ]

                readable_text = "\n\n".join(paragraphs)

                if len(readable_text.strip()) > 200:

                    extracted_text = readable_text

                    extraction_method = "Readability"

            except Exception:
                pass

        # ------------------------------------------
        # STEP 6: BEAUTIFULSOUP FALLBACK
        # ------------------------------------------

        if not extracted_text:

            for tag in soup([
                "script",
                "style",
                "nav",
                "footer",
                "header",
                "aside",
                "noscript",
                "iframe",
                "form"
            ]):
                tag.decompose()

            paragraphs = [
                p.get_text(" ", strip=True)
                for p in soup.find_all("p")
                if len(p.get_text(strip=True)) > 30
            ]

            extracted_text = "\n\n".join(paragraphs)

            extraction_method = "BeautifulSoup"

        # ------------------------------------------
        # STEP 7: VALIDATE EXTRACTED CONTENT
        # ------------------------------------------

        if not extracted_text or not extracted_text.strip():

            return (
                "Could not extract meaningful content "
                "from the provided webpage."
            )

        # ------------------------------------------
        # STEP 8: CLEAN EXTRACTED TEXT
        # ------------------------------------------

        title = clean_text(title)

        extracted_text = clean_text(extracted_text)

        # ------------------------------------------
        # STEP 9: FORMAT PARAGRAPHS
        # ------------------------------------------

        paragraphs = [
            paragraph.strip()
            for paragraph in re.split(
                r'\n\s*\n',
                extracted_text
            )
            if paragraph.strip()
        ]

        formatted_content = "\n\n".join(
            f"Paragraph {index}:\n{paragraph}"
            for index, paragraph in enumerate(
                paragraphs,
                start=1
            )
        )

        # ------------------------------------------
        # STEP 10: FINAL HUMAN-READABLE REPORT
        # ------------------------------------------

        output = (
            f"WEBPAGE SCRAPING REPORT\n\n"

            f"Title: {title}\n"
            f"Source URL: {final_url}\n"
            f"Extraction Method: {extraction_method}\n"
            f"Total Paragraphs: {len(paragraphs)}\n\n"

            f"EXTRACTED CONTENT\n\n"
            f"{formatted_content}"
        )

        return output[:15000]

    except requests.exceptions.Timeout:

        return "Request timed out while scraping the webpage."

    except requests.exceptions.HTTPError as e:

        return f"HTTP error occurred: {str(e)}"

    except requests.exceptions.RequestException as e:

        return f"Webpage request failed: {str(e)}"

    except Exception as e:

        return f"Web scraping failed: {str(e)}"


# ==============================================
# 8. EXPORT ALL LANGCHAIN TOOLS
# ==============================================

tools = [
    web_search,
    scrape_url
]