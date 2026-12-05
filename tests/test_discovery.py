"""
Tests for URL parsing and discovery mechanisms.
"""

from crawler.discovery_sources import parse_workflow_url, DiscoverySource


def test_parse_workflow_url():
    url1 = "https://n8n.io/workflows/900000001-hsl-demo-spreadsheet-inventory-ledger/"
    res1 = parse_workflow_url(url1)
    assert res1 is not None
    assert res1[0] == 900000001
    assert res1[1] == "hsl-demo-spreadsheet-inventory-ledger"
    assert res1[2] == "https://n8n.io/workflows/900000001-hsl-demo-spreadsheet-inventory-ledger/"

    url2 = "https://n8n.io/workflows/900000002/"
    res2 = parse_workflow_url(url2)
    assert res2 is not None
    assert res2[0] == 900000002
    assert res2[2] == "https://n8n.io/workflows/900000002/"

    invalid = "https://n8n.io/integrations/slack/"
    assert parse_workflow_url(invalid) is None


def test_discovery_storage(test_db):
    ds = DiscoverySource()
    sample = [
        {"workflow_id": 101, "slug": "test-wf-101", "canonical_url": "https://n8n.io/workflows/101-test/", "discovery_source": "sitemap"},
        {"workflow_id": 102, "slug": "test-wf-102", "canonical_url": "https://n8n.io/workflows/102-test/", "discovery_source": "search_api"},
    ]
    inserted = ds.store_discovered(sample)
    assert inserted >= 2

    # Re-inserting should update without error
    inserted_again = ds.store_discovered(sample)
    assert inserted_again >= 2


def test_synthetic_sitemap_discovery():
    class OfflineClient:
        def fetch(self, url):
            assert url == "https://example.invalid/catalog.xml"
            return {"status_code": 200, "content": """
                <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
                  <url><loc>https://n8n.io/workflows/900000001-hsl-demo-spreadsheet-inventory-ledger/</loc></url>
                  <url><loc>https://n8n.io/workflows/900000002/</loc></url>
                </urlset>"""}
    records = DiscoverySource(client=OfflineClient()).discover_from_sitemap(
        "https://example.invalid/catalog.xml", limit=1)
    assert len(records) == 1
    assert records[0]["workflow_id"] == 900000001
    assert records[0]["discovery_source"] == "sitemap"
