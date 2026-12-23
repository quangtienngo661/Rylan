"""HTML snippets are copied from real Help Center articles, trimmed for length."""
import pytest

from scraper.writer import to_markdown


# --- content that mentions pricing, sign-up or shop links must survive ---

@pytest.mark.parametrize("html, expected", [
    (
        '<ul><li>An OptiSigns account - <a href="https://www.optisigns.com/pricing">'
        '<strong>Standard Plan or higher</strong></a></li><li>A screen</li></ul>',
        "* An OptiSigns account - [**Standard Plan or higher**](https://www.optisigns.com/pricing)\n* A screen\n",
    ),
    (
        '<p>In OptiSigns, sign in at <a href="https://app.optisigns.com">app.optisigns.com</a>, '
        'then open <strong>Room Integrations</strong>.</p>',
        "In OptiSigns, sign in at [app.optisigns.com](https://app.optisigns.com), "
        "then open **Room Integrations**.\n",
    ),
    (
        '<ul><li><strong>An OptiSigns account.</strong> '
        '<a href="https://www.optisigns.com/free-trial">Sign up for a free trial</a> '
        '— you only pay for rooms you activate signage on.</li></ul>',
        "* **An OptiSigns account.** [Sign up for a free trial](https://www.optisigns.com/free-trial) "
        "— you only pay for rooms you activate signage on.\n",
    ),
    (
        '<p><a href="https://amzn.to/3o1caHS">NIERBO 2x2 HDMI Video Wall Controller</a></p>',
        "[NIERBO 2x2 HDMI Video Wall Controller](https://amzn.to/3o1caHS)\n",
    ),
    (
        "<p>It doesn't apply to devices bought from shop.optisigns.com or Amazon.</p>",
        "It doesn't apply to devices bought from shop.optisigns.com or Amazon.\n",
    ),
])
def test_keeps_text_around_commercial_links(html, expected):
    assert to_markdown(html) == expected


@pytest.mark.parametrize("heading", ["Pricing and Limits", "Licensing", "Free Trial", "Get started"])
def test_keeps_sections_with_commercial_headings(heading):
    html = f"<h2>{heading}</h2><p>It costs <strong>$25 per month</strong>.</p><hr><h2>Next</h2>"

    assert to_markdown(html) == f"## {heading}\n\nIt costs **$25 per month**.\n\n---\n\n## Next\n"


def test_keeps_note_table_that_links_to_pricing():
    html = (
        "<table><tbody><tr><td><strong>NOTE</strong></td></tr><tr><td>You must be a "
        '<a href="https://www.optisigns.com/pricing">Pro Plus subscriber</a>.</td></tr></tbody></table><p>Next.</p>'
    )

    markdown = to_markdown(html)

    assert "| **NOTE** |" in markdown
    assert "| You must be a [Pro Plus subscriber](https://www.optisigns.com/pricing). |" in markdown


# --- table of contents ---

TOC = '<ul><li><a href="#Need">What You\'ll Need</a></li><li><a href="#Add">Add an App</a></li></ul>'


def test_removes_table_of_contents_and_its_label():
    html = f"<p>Intro.</p><p>In this article:</p>{TOC}<hr><h2>What You'll Need</h2>"

    assert to_markdown(html) == "Intro.\n\n---\n\n## What You'll Need\n"


def test_keeps_sentence_that_introduces_the_table_of_contents():
    html = f"<p>In this article, we'll show how to restore deleted content.</p>{TOC}"

    assert to_markdown(html) == "In this article, we'll show how to restore deleted content.\n"


def test_removes_nested_table_of_contents():
    html = (
        '<p>Intro.</p><ul><li><a href="#Types">Types</a><br/><ul><li><a href="#Lite">Kiosk Lite</a></li>'
        '<li><a href="#Pro">Kiosk Pro</a></li></ul></li></ul>'
    )

    assert to_markdown(html) == "Intro.\n"


def test_keeps_list_that_only_mentions_in_page_links():
    html = (
        '<ul><li>Network issues, <a href="#Network">see above</a>.</li>'
        "<li>Check that a Playlist is assigned.</li></ul>"
    )

    assert to_markdown(html) == (
        "* Network issues, [see above](#Network).\n* Check that a Playlist is assigned.\n"
    )


def test_keeps_whole_list_when_only_some_items_are_in_page_links():
    html = '<ul><li><a href="#Types">Types</a></li><li>How can I lock down my kiosk?</li></ul>'

    assert to_markdown(html) == "* [Types](#Types)\n* How can I lock down my kiosk?\n"


def test_keeps_list_of_links_to_other_articles():
    html = (
        '<h2>Related Articles</h2><ul><li><a href="/hc/en-us/articles/1">Playlists</a></li>'
        '<li><a href="/hc/en-us/articles/2">Schedules</a></li></ul>'
    )

    assert to_markdown(html) == (
        "## Related Articles\n\n* [Playlists](/hc/en-us/articles/1)\n* [Schedules](/hc/en-us/articles/2)\n"
    )


# --- promotional sign-off ---

@pytest.mark.parametrize("link", [
    ' <a href="https://www.optisigns.com/"><span>digital signage software</span></a>',
    '<a href="https://www.optisigns.com/"> <span>digital signage software</span></a>',
])
def test_removes_slogan_but_keeps_support_contact(link):
    html = (
        f"<p>OptiSigns is the leader in{link}. If you have any questions, contact "
        '<a href="mailto:support@optisigns.com">support@optisigns.com</a>.</p>'
    )

    assert to_markdown(html) == (
        "If you have any questions, contact [support@optisigns.com](mailto:support@optisigns.com).\n"
    )


def test_removes_paragraph_that_is_only_the_slogan():
    html = (
        "<p>Done.</p><p>OptiSigns is the leader in "
        '<a href="https://www.optisigns.com/">digital signage software</a>.</p>'
    )

    assert to_markdown(html) == "Done.\n"


# --- page chrome and embeds ---

def test_removes_page_chrome():
    html = "<nav><a href='/hc'>Home</a></nav><style>p{}</style><p>Body.</p><script>track()</script>"

    assert to_markdown(html) == "Body.\n"


@pytest.mark.parametrize("html, expected", [
    ('<iframe src="//www.youtube-nocookie.com/embed/abc"></iframe>',
     "[Embedded media](https://www.youtube-nocookie.com/embed/abc)\n"),
    ('<video src="https://x.test/v" title="How to Change Your Plan"></video>',
     "[How to Change Your Plan](https://x.test/v)\n"),
])
def test_turns_embeds_into_links(html, expected):
    assert to_markdown(html) == expected


# --- formatting ---

def test_preserves_headings_code_blocks_and_relative_links():
    html = '<h2>Call the API</h2><pre><code>{\n  "a": 1\n}</code></pre><p><a href="/hc/x">Docs</a></p>'

    assert to_markdown(html) == '## Call the API\n\n```\n{\n  "a": 1\n}\n```\n\n[Docs](/hc/x)\n'


def test_drops_empty_headings():
    assert to_markdown("<p>a</p><h2> </h2><h3>b</h3>") == "a\n\n### b\n"


def test_keeps_space_inside_blank_formatting():
    html = "<p>clicking through<strong> </strong>here</p>"

    assert to_markdown(html) == "clicking through here\n"


@pytest.mark.parametrize("html, expected", [
    ('<h4><img src="https://x.test/i" alt="Menu"></h4>', "#### ![Menu](https://x.test/i)\n"),
    ('<table><tbody><tr><td>Tip <img src="https://x.test/i" alt="Menu"></td></tr></tbody></table>',
     "|  |\n| --- |\n| Tip ![Menu](https://x.test/i) |\n"),
    ('<table><tbody><tr><td><figure><img src="https://x.test/i" alt="Menu"></figure></td></tr></tbody></table>',
     "|  |\n| --- |\n| ![Menu](https://x.test/i) |\n"),
])
def test_keeps_images_in_headings_and_tables(html, expected):
    assert to_markdown(html) == expected


def test_empty_body():
    assert to_markdown("") == "\n"
