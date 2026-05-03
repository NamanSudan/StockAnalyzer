# Stock Analyzer

DATA 200 Lab 2
San Jose State University

A Python stock tracking application with both a console version and a Tkinter GUI version. You can add stocks, buy and sell shares, add daily price history, save and load to a small SQLite database, import historical price data from a Yahoo! Finance CSV file, and view a price chart with matplotlib. There is also a Selenium based web scraper that can pull history from Yahoo! Finance.

## Files

```
StockAnalyzer/
  stock_class.py            Stock and DailyData classes
  stock_data.py             Database functions, web scraping, CSV import
  stock_console.py          Console interface (menus)
  stock_GUI.py              Tkinter GUI interface
  stocks.py                 Small wrapper that launches the GUI
  utilities.py              Helper functions (clear screen, sort, chart)
  requirements.txt          Python packages
  README.md                 This file
  chromedriver              Bundled ChromeDriver (Chrome 147, arm64 Mac)
  sample_data/
    MSFT_history.csv        Sample CSV file used for testing CSV import
  tests/
    test_console_helpers.py Unit tests for sorting, save/load, CSV import
```

The SQLite database file `stocks.db` is created automatically the first time you save data. It is not checked into the repo.

## Setup

The project uses a local virtual environment in the `venv/` directory.

To create a new venv:

```
python3 -m venv venv
venv/bin/pip install -r requirements.txt
```

Tkinter is part of the standard Python install on macOS, so it does not need to be in requirements.txt. You can confirm Tkinter is available with:

```
venv/bin/python3 -c "import tkinter; print('tk OK', tkinter.TkVersion)"
```

If you installed Python with Homebrew on macOS and `import tkinter` fails, install the matching Tk package and recreate the venv:

```
brew install python-tk@3.13
```

Then delete `venv/` and run the venv creation step again.

## How to run the console version

From inside `StockAnalyzer/`:

```
venv/bin/python3 stock_console.py
```

The main menu has options for managing stocks, adding daily data, viewing reports, viewing charts, and managing data (save, load, web scrape, CSV import).

## How to run the GUI version

From inside `StockAnalyzer/`:

```
venv/bin/python3 stock_GUI.py
```

The GUI has a Main tab for adding stocks, buying or selling shares, deleting stocks, and adding daily data. The History tab shows the daily price and volume rows. The Report tab shows a per stock report. The File menu has Load and Save. The Web menu has Scrape Data and Import CSV. The Chart menu shows the price chart.

## How to run the tests

From inside `StockAnalyzer/`:

```
venv/bin/python3 stock_class.py
venv/bin/python3 -m unittest tests.test_console_helpers -v
```

The first command runs the built in unit test from the lab template that checks the Stock class. The second command runs the helper tests that cover sorting, save and load round trip, and CSV import.

## CSV Import

A sample file is included at `sample_data/MSFT_history.csv` with 18 daily rows for MSFT in January 2025. To test CSV import in the GUI, add a stock with symbol `MSFT`, select it in the list, then use Web > Import CSV From Yahoo! Finance and pick that file. The History and Report tabs should show 18 rows.

You can also download a fresh CSV from Yahoo! Finance (https://finance.yahoo.com/) and pick that file instead.

## Web Scraping

The web scraper uses Selenium with the bundled ChromeDriver and BeautifulSoup. It opens Yahoo! Finance for each symbol in the portfolio, parses the history table, and stores up to about 60 days of daily rows.

Notes:
1. The bundled `chromedriver` is built for Chrome major version 147 on arm64 macOS. If your Chrome version is different, replace this file with the matching driver from https://googlechromelabs.github.io/chrome-for-testing/.
2. Yahoo! Finance changes its page layout often and sometimes blocks automated browsers, so the scraper can fail or return zero records. If that happens, use the CSV import path instead.
3. On a fresh macOS install you may have to allow the chromedriver binary in System Settings > Privacy & Security the first time it runs.
