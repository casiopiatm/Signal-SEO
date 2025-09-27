import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database import SessionLocal
from app.models.issue_type import IssueType

def seed_issue_types():
    db = SessionLocal()

    issue_types_data = [
        {
            'code': 'MISSING_TITLE',
            'category': 'meta',
            'name': 'Missing Title Tag',
            'description': 'The page does not have a title tag, which is critical for SEO',
            'severity': 'critical',
            'auto_fixable': False,
            'fix_suggestion': 'Add a descriptive <title> tag in the <head> section'
        },
        {
            'code': 'SHORT_TITLE',
            'category': 'meta',
            'name': 'Title Too Short',
            'description': 'The title tag is less than 30 characters',
            'severity': 'high',
            'auto_fixable': False,
            'fix_suggestion': 'Expand the title to 50-60 characters for optimal SEO'
        },
        {
            'code': 'LONG_TITLE',
            'category': 'meta',
            'name': 'Title Too Long',
            'description': 'The title tag exceeds 60 characters and may be truncated in search results',
            'severity': 'medium',
            'auto_fixable': False,
            'fix_suggestion': 'Shorten the title to 50-60 characters'
        },
        {
            'code': 'MISSING_META_DESC',
            'category': 'meta',
            'name': 'Missing Meta Description',
            'description': 'The page does not have a meta description tag',
            'severity': 'high',
            'auto_fixable': False,
            'fix_suggestion': 'Add a meta description tag with 150-160 characters'
        },
        {
            'code': 'SHORT_META_DESC',
            'category': 'meta',
            'name': 'Meta Description Too Short',
            'description': 'The meta description is less than 120 characters',
            'severity': 'medium',
            'auto_fixable': False,
            'fix_suggestion': 'Expand the meta description to 150-160 characters'
        },
        {
            'code': 'LONG_META_DESC',
            'category': 'meta',
            'name': 'Meta Description Too Long',
            'description': 'The meta description exceeds 160 characters',
            'severity': 'low',
            'auto_fixable': False,
            'fix_suggestion': 'Shorten the meta description to 150-160 characters'
        },
        {
            'code': 'MISSING_H1',
            'category': 'content',
            'name': 'Missing H1 Tag',
            'description': 'The page does not have an H1 heading',
            'severity': 'critical',
            'auto_fixable': False,
            'fix_suggestion': 'Add a single H1 tag that describes the main topic of the page'
        },
        {
            'code': 'MULTIPLE_H1',
            'category': 'content',
            'name': 'Multiple H1 Tags',
            'description': 'The page has more than one H1 tag',
            'severity': 'high',
            'auto_fixable': False,
            'fix_suggestion': 'Use only one H1 tag per page'
        },
        {
            'code': 'MISSING_ALT',
            'category': 'content',
            'name': 'Images Without Alt Text',
            'description': 'One or more images are missing alt attributes',
            'severity': 'medium',
            'auto_fixable': False,
            'fix_suggestion': 'Add descriptive alt text to all images'
        },
        {
            'code': 'BROKEN_LINK',
            'category': 'technical',
            'name': 'Broken Link',
            'description': 'The page contains one or more broken links (404 errors)',
            'severity': 'high',
            'auto_fixable': False,
            'fix_suggestion': 'Fix or remove broken links'
        },
        {
            'code': 'SLOW_LOAD',
            'category': 'performance',
            'name': 'Slow Page Load',
            'description': 'The page takes more than 3 seconds to load',
            'severity': 'high',
            'auto_fixable': False,
            'fix_suggestion': 'Optimize images, minify CSS/JS, enable caching'
        },
        {
            'code': 'NO_MOBILE_VIEWPORT',
            'category': 'mobile',
            'name': 'Missing Viewport Meta Tag',
            'description': 'The page does not have a viewport meta tag for mobile optimization',
            'severity': 'high',
            'auto_fixable': False,
            'fix_suggestion': 'Add <meta name="viewport" content="width=device-width, initial-scale=1"> to <head>'
        },
        {
            'code': 'NO_CANONICAL',
            'category': 'technical',
            'name': 'Missing Canonical URL',
            'description': 'The page does not specify a canonical URL',
            'severity': 'medium',
            'auto_fixable': False,
            'fix_suggestion': 'Add a canonical link tag to prevent duplicate content issues'
        },
        {
            'code': 'NO_SCHEMA',
            'category': 'structured_data',
            'name': 'Missing Schema Markup',
            'description': 'The page does not have schema.org structured data',
            'severity': 'low',
            'auto_fixable': False,
            'fix_suggestion': 'Add JSON-LD schema markup relevant to your content type'
        },
        {
            'code': 'THIN_CONTENT',
            'category': 'content',
            'name': 'Thin Content',
            'description': 'The page has less than 300 words of content',
            'severity': 'medium',
            'auto_fixable': False,
            'fix_suggestion': 'Add more valuable content to improve SEO'
        },
        {
            'code': 'DUPLICATE_TITLE',
            'category': 'meta',
            'name': 'Duplicate Title',
            'description': 'This title appears on multiple pages',
            'severity': 'high',
            'auto_fixable': False,
            'fix_suggestion': 'Make each page title unique'
        },
        {
            'code': 'DUPLICATE_META_DESC',
            'category': 'meta',
            'name': 'Duplicate Meta Description',
            'description': 'This meta description appears on multiple pages',
            'severity': 'medium',
            'auto_fixable': False,
            'fix_suggestion': 'Make each meta description unique'
        },
        {
            'code': 'NO_HTTPS',
            'category': 'security',
            'name': 'No HTTPS',
            'description': 'The page is not served over HTTPS',
            'severity': 'critical',
            'auto_fixable': False,
            'fix_suggestion': 'Install an SSL certificate and redirect HTTP to HTTPS'
        },
        {
            'code': 'TOO_MANY_LINKS',
            'category': 'content',
            'name': 'Too Many Links',
            'description': 'The page has more than 100 links',
            'severity': 'low',
            'auto_fixable': False,
            'fix_suggestion': 'Reduce the number of links to improve crawl efficiency'
        },
        {
            'code': 'MISSING_LANG',
            'category': 'technical',
            'name': 'Missing Language Attribute',
            'description': 'The HTML tag does not specify a language',
            'severity': 'low',
            'auto_fixable': False,
            'fix_suggestion': 'Add lang attribute to <html> tag (e.g., <html lang="en">)'
        }
    ]

    for data in issue_types_data:
        existing = db.query(IssueType).filter(IssueType.code == data['code']).first()
        if not existing:
            issue_type = IssueType(**data)
            db.add(issue_type)

    db.commit()
    print(f"Seeded {len(issue_types_data)} issue types")
    db.close()

if __name__ == "__main__":
    seed_issue_types()