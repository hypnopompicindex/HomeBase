
import os
import django
from datetime import datetime

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'homebase.settings')
django.setup()

from homebase.services import MLBNewsService
from django.template import Context, Template

def test_date_parsing_and_formatting():
    # Example RSS XML data
    xml_data = b"""<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
        <channel>
            <item>
                <title>Test Story</title>
                <link>http://example.com</link>
                <description>Test Description</description>
                <pubDate>Sun, 12 Apr 2026 20:29:00 GMT</pubDate>
            </item>
        </channel>
    </rss>
    """
    
    # Test parsing
    news_items = MLBNewsService._parse_rss(xml_data)
    story = news_items[0]
    pub_date = story['pubDate']
    
    print(f"Parsed pubDate: {pub_date} (Type: {type(pub_date)})")
    
    if not isinstance(pub_date, datetime):
        print("FAILED: pubDate is not a datetime object")
        return

    # Test template formatting (12h format)
    # g: Hour, 12-hour format without leading zeros (1 to 12)
    # i: Minutes, 2 digits (00 to 59)
    # a: 'am' or 'pm'
    template_str = '{{ pub_date|date:"M j, Y, g:i a" }}'
    template = Template(template_str)
    context = Context({'pub_date': pub_date})
    rendered = template.render(context)
    
    print(f"Rendered date: {rendered}")
    
    # Expected output for 20:29 is 8:29 pm
    if "8:29 pm" in rendered:
        print("SUCCESS: 12h format correctly rendered")
    else:
        print("FAILED: 12h format not found in rendered output")

if __name__ == "__main__":
    test_date_parsing_and_formatting()
