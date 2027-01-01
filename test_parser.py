import unittest
from unittest import mock
import sync_yards
from sync_yards import parse, next_page, fetch_all_pages, YARDS

BASE = YARDS['north']


def card(title, stock, vin, row='128', space='11'):
    slug = title.lower().replace(' ', '-')
    return f'''<article><div><a href="{BASE}/{slug}/{vin}"><img src="https://cdn.pypapps.com/carbuy/{vin}.jpg?w=500&h=500"></a><span>+9</span></div>
<div><h2><a href="{BASE}/{slug}/{vin}">{title}</a></h2><p>White · {stock}</p>
<div><p>Yard Location</p><dl><div><dt>Section</dt><dd>Domestic</dd></div><div><dt>Row</dt><dd>{row}</dd></div><div><dt>Space</dt><dd>{space}</dd></div></dl></div>
<p>VIN {vin}</p><p>Available 01/01/2027</p><a href="/x">Compatible Parts</a></div></article>'''


PAGE1 = ('<h2>This website uses cookies</h2>' + card('2008 JEEP COMMANDER', '1581-96202', '1J8HG48K28C202966')
         + card('2014 JEEP PATRIOT', '1581-96080', '1C4NJPBA6ED758863', space='12')
         + '<a href="/yard-inventory/4555-w-north-avenue?page=2">More vehicles</a>')
PAGE2 = ('<a href="/yard-inventory/4555-w-north-avenue">← Previous vehicles</a>'
         + card('2010 GMC ACADIA', '1581-96275', '1GKLVLED3AJ186595')
         + '<a href="/yard-inventory/4555-w-north-avenue?page=3">More vehicles</a>')


class ParserTest(unittest.TestCase):
    def test_old_layout_card(self):
        html = '<h3>2015 HONDA CR-Z</h3><div>Blue · 1581-94613 Yard location Section Front Yard | Row A | Space 3 VIN JHMZF1D63FS001455 Available 10/23/2026</div>'
        cars = parse(html, 'north')
        self.assertEqual(len(cars), 1)
        self.assertEqual((cars[0]['vin'], cars[0]['row'], cars[0]['model']), ('JHMZF1D63FS001455', 'A', 'Cr-Z'))

    def test_new_layout_cards(self):
        cars = parse(PAGE1, 'north')
        self.assertEqual(len(cars), 2)
        c = cars[0]
        self.assertEqual((c['year'], c['make'], c['model']), (2008, 'Jeep', 'Commander'))
        self.assertEqual((c['section'], c['row'], c['space']), ('Domestic', '128', '11'))
        self.assertEqual((c['stock'], c['vin'], c['availableDate']), ('1581-96202', '1J8HG48K28C202966', '2027-01-01'))
        self.assertIn('1J8HG48K28C202966', c['imageUrl'])
        self.assertTrue(c['vehicleUrl'].startswith(BASE))
        self.assertIn('1C4NJPBA6ED758863', cars[1]['imageUrl'])

    def test_pagination(self):
        self.assertEqual(next_page(PAGE1, BASE, BASE), BASE + '?page=2')
        self.assertIsNone(next_page('<a href="/yard-inventory/4555-w-north-avenue">← Previous vehicles</a>', BASE, BASE))

    def test_full_scan_ends_on_404(self):
        pages = {BASE: (200, PAGE1), BASE + '?page=2': (200, PAGE2), BASE + '?page=3': (404, '')}

        def get(url, **_):
            return mock.Mock(status_code=pages[url][0], text=pages[url][1])
        cars, count = fetch_all_pages('north', BASE, session=mock.Mock(get=get), delay=0)
        self.assertEqual((len(cars), count), (3, 2))

    def test_recent_scan_is_kept(self):
        now = sync_yards.dt.datetime(2027, 1, 2, tzinfo=sync_yards.dt.timezone.utc)
        entry = {'status': 'partial', 'vehicles': [1], 'checkedAt': '2027-01-01T12:00:00Z'}
        self.assertTrue(sync_yards.scanned_recently(entry, now))
        self.assertFalse(sync_yards.scanned_recently({**entry, 'status': 'stale'}, now))
        self.assertFalse(sync_yards.scanned_recently({**entry, 'checkedAt': '2026-12-31T00:00:00Z'}, now))

    def test_feed_check_flags_old_yards(self):
        import check_feed
        now = sync_yards.dt.datetime(2027, 1, 3, tzinfo=sync_yards.dt.timezone.utc)
        feed = {'yards': {y: {'checkedAt': '2027-01-02T12:00:00Z'} for y in check_feed.YARDS}}
        self.assertEqual(check_feed.overdue(feed, now), [])
        feed['yards']['north']['checkedAt'] = '2027-01-01T06:00:00Z'
        del feed['yards']['south']
        self.assertEqual([p.split(':')[0] for p in check_feed.overdue(feed, now)], ['north', 'south'])

    def test_no_fake_cars(self):
        self.assertEqual(parse('<h2>Latest News</h2>', 'south'), [])


if __name__ == '__main__':
    unittest.main()
