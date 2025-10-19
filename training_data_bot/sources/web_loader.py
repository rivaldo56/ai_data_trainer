"""
Web Loader - The Internet Detective

This worker specializes in reading websites with full HTML parsing!
"""

import asyncio
from typing import Optional
from urllib.parse import urlparse
import httpx
from bs4 import BeautifulSoup
import re

from ..models import Document, DocumentType
from ..core.logging import get_logger
from ..core.exceptions import DocumentLoadError, NetworkError
from ..core.config import settings


class WebLoader:
    """
    Loader for web content with intelligent HTML parsing.
    
    Features:
    - Async HTTP requests
    - HTML cleaning and text extraction
    - Metadata extraction (title, description, author)
    - Link extraction
    - Retry logic for failed requests
    """
    
    def __init__(
        self, 
        timeout: int = 30,
        user_agent: Optional[str] = None
    ):
        """
        Initialize the web loader.
        
        Args:
            timeout: Request timeout in seconds
            user_agent: Custom user agent string
        """
        self.logger = get_logger("WebLoader")
        self.timeout = timeout
        self.user_agent = user_agent or "Mozilla/5.0 (Training Data Bot) AppleWebKit/537.36"
        
    async def load(self, url: str, **kwargs) -> Document:
        """
        Load content from a web URL with intelligent parsing.
        
        Args:
            url: Web URL to load
            **kwargs: Additional options
                - extract_links (bool): Extract links from page
                - clean_html (bool): Clean HTML tags (default: True)
        
        Returns:
            Document object with web content and metadata
        """
        if not url.startswith(('http://', 'https://')):
            raise DocumentLoadError(f"Invalid URL: {url}")
        
        self.logger.info(f"Loading web content: {url}")
        
        try:
            # Fetch HTML content
            html = await self._fetch_url(url)
            
            # Parse HTML
            soup = BeautifulSoup(html, 'lxml')
            
            # Extract main content
            content = self._extract_text(soup, kwargs.get('clean_html', True))
            
            # Extract metadata
            metadata = self._extract_metadata(soup, url)
            
            # Extract links if requested
            if kwargs.get('extract_links', False):
                metadata['links'] = self._extract_links(soup, url)
            
            # Get title for document name
            title = metadata.get('title', urlparse(url).netloc)
            
            return Document(
                name=title[:100],  # Limit title length
                content=content,
                type=DocumentType.WEB,
                source=url,
                metadata=metadata
            )
        
        except httpx.HTTPError as e:
            raise NetworkError(
                f"Failed to fetch URL: {url}",
                details={"url": url, "error": str(e)},
                original_error=e
            )
        except Exception as e:
            self.logger.error(f"Failed to load web content {url}: {str(e)}")
            raise DocumentLoadError(
                f"Failed to load web content: {url}",
                details={"url": url, "error": str(e)},
                original_error=e
            )
    
    async def _fetch_url(self, url: str, max_retries: int = 3) -> str:
        """
        Fetch URL content with retry logic.
        
        Args:
            url: URL to fetch
            max_retries: Maximum number of retries
        
        Returns:
            HTML content
        """
        headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        }
        
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(
                    timeout=self.timeout,
                    follow_redirects=True
                ) as client:
                    response = await client.get(url, headers=headers)
                    response.raise_for_status()
                    return response.text
            
            except httpx.HTTPError as e:
                if attempt == max_retries - 1:
                    raise
                self.logger.warning(f"Retry {attempt + 1}/{max_retries} for {url}")
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        raise NetworkError(f"Failed to fetch {url} after {max_retries} attempts")
    
    def _extract_text(self, soup: BeautifulSoup, clean: bool = True) -> str:
        """
        Extract main text content from HTML.
        
        Args:
            soup: BeautifulSoup object
            clean: Whether to clean and format text
        
        Returns:
            Extracted text
        """
        # Remove script and style elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            element.decompose()
        
        # Get text
        text = soup.get_text(separator='\n')
        
        if clean:
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def _extract_metadata(self, soup: BeautifulSoup, url: str) -> dict:
        """
        Extract metadata from HTML.
        
        Args:
            soup: BeautifulSoup object
            url: Source URL
        
        Returns:
            Dictionary of metadata
        """
        metadata = {
            'url': url,
            'domain': urlparse(url).netloc
        }
        
        # Extract title
        if soup.title:
            metadata['title'] = soup.title.string.strip()
        
        # Extract meta tags
        meta_tags = {
            'description': ['name', 'description'],
            'keywords': ['name', 'keywords'],
            'author': ['name', 'author'],
            'og:title': ['property', 'og:title'],
            'og:description': ['property', 'og:description'],
        }
        
        for key, (attr, value) in meta_tags.items():
            tag = soup.find('meta', attrs={attr: value})
            if tag and tag.get('content'):
                metadata[key] = tag.get('content')
        
        # Extract headings
        headings = []
        for h in soup.find_all(['h1', 'h2', 'h3']):
            if h.string:
                headings.append(h.string.strip())
        metadata['headings'] = headings[:10]  # Limit to first 10
        
        return metadata
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> list:
        """
        Extract all links from HTML.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative links
        
        Returns:
            List of links
        """
        links = []
        base_domain = urlparse(base_url).netloc
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            
            # Skip anchors and javascript
            if href.startswith('#') or href.startswith('javascript:'):
                continue
            
            # Convert relative URLs to absolute
            if not href.startswith(('http://', 'https://')):
                href = f"{base_url.rstrip('/')}/{href.lstrip('/')}"
            
            links.append({
                'url': href,
                'text': link.get_text().strip()[:100],
                'external': urlparse(href).netloc != base_domain
            })
        
        return links[:100]  # Limit to 100 links
