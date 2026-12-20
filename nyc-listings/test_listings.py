import unittest
from listings import example, price, summarize


class ListingTests(unittest.TestCase):
    def test_different_denominators(self):
        result = summarize(example())
        self.assertEqual(result['duplicates_removed'], 1)
        self.assertEqual(result['overall'], dict(listings=4, priced=3, median=180, mean=160))
        self.assertEqual(result['boroughs']['Queens']['median'], 135)
        self.assertEqual(result['room_types'], {'Private room':2,'Entire home':2})

    def test_conflicting_id(self):
        first = example()[0]
        with self.assertRaises(ValueError):
            summarize([first,dict(first,price=999)])

    def test_missing_and_formatted_prices(self):
        self.assertEqual(price('$1,234.50'), 1234.5)
        for invalid in ('1,2', '0', -1, None, 'NaN', 'inf'):
            self.assertIsNone(price(invalid))
        self.assertIsNone(summarize([example()[3]])['overall']['median'])
        self.assertEqual(summarize([])['overall']['listings'],0)
