"""Remove navigation and promotional elements from article HTML.

Rules match on HTML structure, never on what a link points to: articles use
pricing, sign-up and shop links inside real requirements and instructions.
"""
import re

from bs4 import BeautifulSoup, Tag

PAGE_CHROME = ["nav", "script", "style", "noscript"]
LISTS = ["ul", "ol"]
HEADINGS = ["h1", "h2", "h3", "h4", "h5", "h6"]
INLINE_FORMATTING = ["strong", "b", "em", "i", "u", "span"]

TOC_LABEL = re.compile(r"(in this article|on this page|table of contents|contents)\s*:?", re.IGNORECASE)
HOMEPAGE_URL = re.compile(r"^https?://www\.optisigns\.com/?$", re.IGNORECASE)
SLOGAN_START = re.compile(r"OptiSigns is the leader in\s*$", re.IGNORECASE)


def clean_html(html: str) -> BeautifulSoup:
    soup = BeautifulSoup(html or "", "html.parser")

    for element in soup.find_all(PAGE_CHROME):
        element.decompose()

    _remove_tables_of_contents(soup)
    _remove_slogans(soup)
    _remove_empty_headings(soup)
    _unwrap_blank_formatting(soup)
    _replace_embeds_with_links(soup)

    return soup


def _remove_tables_of_contents(soup: BeautifulSoup) -> None:
    outermost_lists = [element for element in soup.find_all(LISTS) if not element.find_parent(LISTS)]

    for element in outermost_lists:
        if not _is_table_of_contents(element):
            continue

        label = element.find_previous_sibling()
        if label and TOC_LABEL.fullmatch(label.get_text(strip=True)):
            label.decompose()
        element.decompose()


def _is_table_of_contents(element: Tag) -> bool:
    items = element.find_all("li")
    return len(items) >= 2 and all(_is_only_in_page_links(item) for item in items)


def _is_only_in_page_links(item: Tag) -> bool:
    """True when the item's own text, ignoring nested lists, is entirely `#anchor` links."""
    links = [link for link in item.find_all("a", href=True) if link.find_parent("li") is item]
    if not links or not all(link["href"].startswith("#") for link in links):
        return False

    own_text = "".join(text for text in item.find_all(string=True) if text.find_parent("li") is item)
    link_text = "".join(link.get_text() for link in links)
    return _without_whitespace(own_text) == _without_whitespace(link_text)


def _without_whitespace(text: str) -> str:
    return re.sub(r"\s+", "", text)


def _remove_slogans(soup: BeautifulSoup) -> None:
    for link in soup.find_all("a", href=HOMEPAGE_URL):
        before, after = link.previous_sibling, link.next_sibling
        if not isinstance(before, str) or not SLOGAN_START.search(before):
            continue

        paragraph = link.parent
        before.replace_with(SLOGAN_START.sub("", before))
        if isinstance(after, str):
            after.replace_with(re.sub(r"^\s*\.?\s*", "", after))
        link.decompose()

        if not paragraph.get_text(strip=True) and not paragraph.find("img"):
            paragraph.decompose()


def _remove_empty_headings(soup: BeautifulSoup) -> None:
    for heading in soup.find_all(HEADINGS):
        if not heading.get_text(strip=True) and not heading.find("img"):
            heading.decompose()


def _unwrap_blank_formatting(soup: BeautifulSoup) -> None:
    """The converter drops `<strong> </strong>` with its space, gluing the words around it."""
    for element in soup.find_all(INLINE_FORMATTING):
        if not element.get_text(strip=True) and not element.find("img"):
            element.unwrap()


def _replace_embeds_with_links(soup: BeautifulSoup) -> None:
    """Markdown has no embeds, so the converter would drop videos and demos."""
    for embed in soup.find_all(["iframe", "video"], src=True):
        link = soup.new_tag("a", href=re.sub(r"^//", "https://", embed["src"]))
        link.string = embed.get("title") or "Embedded media"
        paragraph = soup.new_tag("p")
        paragraph.append(link)
        embed.replace_with(paragraph)
