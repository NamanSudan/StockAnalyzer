# Summary: This module contains the functions used by both console and GUI programs to manage stock data.


import sqlite3
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
import re
import pandas as pd
import os
import csv
import time
from datetime import datetime
from utilities import clear_screen
from utilities import sortDailyData
from stock_class import Stock, DailyData

# Create the SQLite database
def create_database():
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    createStockTableCmd = """CREATE TABLE IF NOT EXISTS stocks (
                            symbol TEXT NOT NULL PRIMARY KEY,
                            name TEXT,
                            shares REAL
                        );"""
    createDailyDataTableCmd = """CREATE TABLE IF NOT EXISTS dailyData (
                                symbol TEXT NOT NULL,
                                date TEXT NOT NULL,
                                price REAL NOT NULL,
                                volume REAL NOT NULL,
                                PRIMARY KEY (symbol, date)
                        );"""   
    cur.execute(createStockTableCmd)
    cur.execute(createDailyDataTableCmd)

# Save stocks and daily data into database
def save_stock_data(stock_list):
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    createStockTableCmd = """CREATE TABLE IF NOT EXISTS stocks (
                            symbol TEXT NOT NULL PRIMARY KEY,
                            name TEXT,
                            shares REAL
                        );"""
    createDailyDataTableCmd = """CREATE TABLE IF NOT EXISTS dailyData (
                                symbol TEXT NOT NULL,
                                date TEXT NOT NULL,
                                price REAL NOT NULL,
                                volume REAL NOT NULL,
                                PRIMARY KEY (symbol, date)
                        );"""
    cur.execute(createStockTableCmd)
    cur.execute(createDailyDataTableCmd)
    cur.execute("DELETE FROM dailyData;")
    cur.execute("DELETE FROM stocks;")
    insertStockCmd = """INSERT INTO stocks
                            (symbol, name, shares)
                            VALUES
                            (?, ?, ?); """
    insertDailyDataCmd = """INSERT INTO dailyData
                                    (symbol, date, price, volume)
                                    VALUES
                                    (?, ?, ?, ?);"""
    for stock in stock_list:
        cur.execute(insertStockCmd, (stock.symbol, stock.name, stock.shares))
        for daily_data in stock.DataList:
            cur.execute(insertDailyDataCmd, (stock.symbol, daily_data.date.strftime("%m/%d/%y"), daily_data.close, daily_data.volume))
    conn.commit()
    conn.close()
    
# Load stocks and daily data from database
def load_stock_data(stock_list):
    stock_list.clear()
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    stockCur = conn.cursor()
    stockSelectCmd = """SELECT symbol, name, shares
                    FROM stocks; """
    stockCur.execute(stockSelectCmd)
    stockRows = stockCur.fetchall()
    for row in stockRows:
        new_stock = Stock(row[0],row[1],row[2])
        dailyDataCur = conn.cursor()
        dailyDataCmd = """SELECT date, price, volume
                        FROM dailyData
                        WHERE symbol=?; """
        selectValue = (new_stock.symbol)
        dailyDataCur.execute(dailyDataCmd,(selectValue,))
        dailyDataRows = dailyDataCur.fetchall()
        for dailyRow in dailyDataRows:
            daily_data = DailyData(datetime.strptime(dailyRow[0],"%m/%d/%y"),float(dailyRow[1]),float(dailyRow[2]))
            new_stock.add_data(daily_data)
        stock_list.append(new_stock)
    sortDailyData(stock_list)

# Get stock price history from web using Web Scraping
def retrieve_stock_web(dateStart,dateEnd,stock_list):
    dateFrom = str(int(time.mktime(time.strptime(dateStart,"%m/%d/%y"))))
    dateTo = str(int(time.mktime(time.strptime(dateEnd,"%m/%d/%y"))))
    recordCount = 0
    # Use bundled ChromeDriver if it exists in the project folder
    localDriverPath = os.path.join(os.path.dirname(os.path.abspath(__file__)),"chromedriver")
    for stock in stock_list:
        stockSymbol = stock.symbol
        url = "https://finance.yahoo.com/quote/"+stockSymbol+"/history?period1="+dateFrom+"&period2="+dateTo+"&interval=1d&filter=history&frequency=1d"
        # Note this code assumes the use of the Chrome browser.
        # You will have to modify if you are using a different browser.
        options = webdriver.ChromeOptions()
        options.add_experimental_option('excludeSwitches',['enable-logging'])
        driver = None
        try:
            if os.path.exists(localDriverPath):
                service = Service(executable_path=localDriverPath)
                driver = webdriver.Chrome(service=service,options=options)
            else:
                driver = webdriver.Chrome(options=options)
            driver.implicitly_wait(20)
            driver.get(url)
            # Give JS some time to render the table
            time.sleep(3)
            soup = BeautifulSoup(driver.page_source,"html.parser")
            dataRows = soup.find_all('tr')
            for row in dataRows:
                td = row.find_all('td')
                rowList = [i.text for i in td]
                columnCount = len(rowList)
                if columnCount == 7:
                    try:
                        d = datetime.strptime(rowList[0],"%b %d, %Y")
                        close = float(rowList[5].replace(',',''))
                        volume = float(rowList[6].replace(',',''))
                        stock.add_data(DailyData(d,close,volume))
                        recordCount += 1
                    except ValueError:
                        # Skip rows that aren't standard price rows
                        continue
        except Exception as e:
            if driver is not None:
                try:
                    driver.quit()
                except:
                    pass
            raise RuntimeWarning("Chrome Driver Failed: " + str(e))
        finally:
            if driver is not None:
                try:
                    driver.quit()
                except:
                    pass
    return recordCount

# Get price and volume history from Yahoo! Finance using CSV import.
def import_stock_web_csv(stock_list,symbol,filename):
    rowCount = 0
    for stock in stock_list:
        if stock.symbol == symbol:
            with open(filename, newline='') as stockdata:
                datareader = csv.reader(stockdata,delimiter=',')
                next(datareader)
                for row in datareader:
                    daily_data = DailyData(datetime.strptime(row[0],"%Y-%m-%d"),float(row[4]),float(row[6]))
                    stock.add_data(daily_data)
                    rowCount += 1
            sortDailyData([stock])
            return rowCount
    return rowCount

def main():
    clear_screen()
    print("This module will handle data storage and retrieval.")

if __name__ == "__main__":
    # execute only if run as a stand-alone script
    main()