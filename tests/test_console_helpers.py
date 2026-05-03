import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from stock_class import Stock, DailyData
from utilities import sortStocks, sortDailyData
import stock_data


class TestSortHelpers(unittest.TestCase):
    def test_sort_stocks_alpha(self):
        s_list = [Stock("MSFT", "Microsoft", 100), Stock("AAPL", "Apple", 50), Stock("GOOG", "Alphabet", 25)]
        sortStocks(s_list)
        self.assertEqual([s.symbol for s in s_list], ["AAPL", "GOOG", "MSFT"])

    def test_sort_daily_data_oldest_first(self):
        s = Stock("MSFT", "Microsoft", 100)
        s.add_data(DailyData(datetime.strptime("01/15/25", "%m/%d/%y"), 420.0, 1000))
        s.add_data(DailyData(datetime.strptime("01/06/25", "%m/%d/%y"), 427.0, 1500))
        s.add_data(DailyData(datetime.strptime("01/10/25", "%m/%d/%y"), 418.0, 2000))
        sortDailyData([s])
        dates = [d.date for d in s.DataList]
        self.assertEqual(dates, sorted(dates))


class TestDatabaseRoundTrip(unittest.TestCase):
    def setUp(self):
        self.db_path = "stocks.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        stock_data.create_database()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_save_and_load_round_trip(self):
        s1 = Stock("MSFT", "Microsoft", 100)
        s1.add_data(DailyData(datetime.strptime("01/06/25", "%m/%d/%y"), 427.85, 20573600))
        s1.add_data(DailyData(datetime.strptime("01/07/25", "%m/%d/%y"), 422.37, 18139100))
        s2 = Stock("AAPL", "Apple", 50)

        original = [s1, s2]
        stock_data.save_stock_data(original)

        loaded = []
        stock_data.load_stock_data(loaded)
        symbols = sorted([s.symbol for s in loaded])
        self.assertEqual(symbols, ["AAPL", "MSFT"])

        msft = [s for s in loaded if s.symbol == "MSFT"][0]
        self.assertEqual(len(msft.DataList), 2)
        self.assertEqual(msft.DataList[0].close, 427.85)

    def test_save_updates_existing_shares(self):
        s = Stock("MSFT", "Microsoft", 100)
        stock_data.save_stock_data([s])

        s.buy(50)
        stock_data.save_stock_data([s])

        loaded = []
        stock_data.load_stock_data(loaded)
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0].shares, 150)

    def test_save_removes_deleted_stocks(self):
        s = Stock("MSFT", "Microsoft", 100)
        stock_data.save_stock_data([s])

        stock_data.save_stock_data([])

        loaded = []
        stock_data.load_stock_data(loaded)
        self.assertEqual(loaded, [])


class TestImportCsv(unittest.TestCase):
    def test_csv_import_returns_18_rows(self):
        s = Stock("MSFT", "Microsoft", 100)
        sl = [s]
        sample = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sample_data", "MSFT_history.csv")
        rows = stock_data.import_stock_web_csv(sl, "MSFT", sample)
        self.assertEqual(rows, 18)
        self.assertEqual(len(s.DataList), 18)

    def test_csv_import_missing_symbol_returns_zero(self):
        s = Stock("MSFT", "Microsoft", 100)
        sl = [s]
        sample = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sample_data", "MSFT_history.csv")
        rows = stock_data.import_stock_web_csv(sl, "AAPL", sample)
        self.assertEqual(rows, 0)
        self.assertEqual(len(s.DataList), 0)


if __name__ == "__main__":
    unittest.main()
