import unittest
from datetime import date
from unittest.mock import patch

from scripts import refresh_dashboard as refresh


OCT = "/sites/default/files/2026-12/australian-petroleum-statistics-data-extract-oct-26.xlsx"
SEP = "/sites/default/files/2026-11/Australian%20Petroleum%20Statistics%20-%20Data%20Extract%20September%202026.xlsx"


def index(*hrefs):
    return "".join(f'<a href="{href}">Workbook</a>' for href in hrefs).encode()


class APSFilenameTests(unittest.TestCase):
    def test_mixed_index_selects_october_even_if_listed_last(self):
        self.assertEqual(refresh.latest_aps_link(index(SEP, OCT)),
                         ("https://www.energy.gov.au" + OCT, date(2026, 10, 1)))

    def test_existing_full_month_and_four_digit_year(self):
        self.assertEqual(refresh.latest_aps_link(index(SEP))[1], date(2026, 9, 1))

    def test_preserves_query_without_using_it_to_identify_period(self):
        query = "?v=2&amp;download=1"
        self.assertEqual(refresh.latest_aps_link(index(OCT + query)),
                         ("https://www.energy.gov.au" + OCT + "?v=2&download=1", date(2026, 10, 1)))

    def test_does_not_accept_unrelated_suffix_or_short_year(self):
        with self.assertRaises(ValueError):
            refresh.latest_aps_link(index(OCT.replace("oct-26", "oct-27"), OCT.replace("oct-26", "oct-260"),
                                          OCT.replace("oct-26", "oct-26-copy"), OCT.replace("oct-26", "oc-26")))

    def test_short_year_uses_index_year_not_clock(self):
        with patch.object(refresh, "APS_PAGE_URL", refresh.APS_PAGE_URL.replace("2026", "2027")):
            self.assertEqual(refresh.latest_aps_link(index(OCT.replace("oct-26", "oct-27")))[1],
                             date(2027, 10, 1))


if __name__ == "__main__":
    unittest.main()
