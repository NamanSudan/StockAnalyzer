# Summary: This module contains the user interface and logic for a console-based version of the stock manager program.

from datetime import datetime
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortStocks, sortDailyData
from os import path
import stock_data


# Main Menu
def main_menu(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Stock Analyzer")
        print("1 - Manage Stocks (Add, Update, Delete, List)")
        print("2 - Add Daily Stock Data (Date, Price, Volume)")
        print("3 - Show Report")
        print("4 - Show Chart")
        print("5 - Manage Data (Save, Load, Retrieve)")
        print("0 - Exit Program")
        option = input("Enter Menu Option: ")
        while option not in ["1","2","3","4","5","0"]:
            clear_screen()
            print("*** Invalid Option, Try again ***")
            print("Stock Analyzer")
            print("1 - Manage Stocks (Add, Update, Delete, List)")
            print("2 - Add Daily Stock Data (Date, Price, Volume)")
            print("3 - Show Report")
            print("4 - Show Chart")
            print("5 - Manage Data (Save, Load, Retrieve)")
            print("0 - Exit Program")
            option = input("Enter Menu Option: ")
        if option == "1":
            manage_stocks(stock_list)
        elif option == "2":
            add_stock_data(stock_list)
        elif option == "3":
            display_report(stock_list)
        elif option == "4":
            display_chart(stock_list)
        elif option == "5":
            manage_data(stock_list)
        else:
            clear_screen()
            print("Goodbye")

# Manage Stocks
def manage_stocks(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Stocks")
        print("1 - Add Stock")
        print("2 - Update Shares")
        print("3 - Delete Stock")
        print("4 - List Stocks")
        print("0 - Exit Manage Stocks")
        option = input("Enter Menu Option: ")
        while option not in ["1","2","3","4","0"]:
            clear_screen()
            print("*** Invalid Option, Try again ***")
            print("1 - Add Stock")
            print("2 - Update Shares")
            print("3 - Delete Stock")
            print("4 - List Stocks")
            print("0 - Exit Manage Stocks")
            option = input("Enter Menu Option: ")
        if option == "1":
            add_stock(stock_list)
        elif option == "2":
            update_shares(stock_list)
        elif option == "3":
            delete_stock(stock_list)
        elif option == "4":
            list_stocks(stock_list)
        else:
            print("Returning to Main Menu")

# Add new stock to track
def add_stock(stock_list):
    clear_screen()
    print("Add Stock")
    symbol = input("Enter Stock Symbol: ").upper().strip()
    if symbol == "":
        print("Symbol cannot be empty.")
        input("Press Enter to continue...")
        return
    for stock in stock_list:
        if stock.symbol == symbol:
            print("Stock already exists.")
            input("Press Enter to continue...")
            return
    name = input("Enter Stock Name: ").strip()
    try:
        shares = float(input("Enter Number of Shares: "))
    except ValueError:
        print("Shares must be a number.")
        input("Press Enter to continue...")
        return
    new_stock = Stock(symbol, name, shares)
    stock_list.append(new_stock)
    print("Stock " + symbol + " added.")
    input("Press Enter to continue...")

# Buy or Sell Shares Menu
def update_shares(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Update Shares")
        print("1 - Buy Shares")
        print("2 - Sell Shares")
        print("0 - Exit Update Shares")
        option = input("Enter Menu Option: ")
        while option not in ["1","2","0"]:
            clear_screen()
            print("*** Invalid Option, Try again ***")
            print("1 - Buy Shares")
            print("2 - Sell Shares")
            print("0 - Exit Update Shares")
            option = input("Enter Menu Option: ")
        if option == "1":
            buy_stock(stock_list)
        elif option == "2":
            sell_stock(stock_list)
        else:
            print("Returning to Manage Stocks")


# Buy Stocks (add to shares)
def buy_stock(stock_list):
    clear_screen()
    print("Buy Shares")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol + " ", end="")
    print("]")
    symbol = input("Which Stock?: ").upper().strip()
    for stock in stock_list:
        if stock.symbol == symbol:
            try:
                shares = float(input("How many shares to buy?: "))
            except ValueError:
                print("Shares must be a number.")
                input("Press Enter to continue...")
                return
            stock.buy(shares)
            print("Bought " + str(shares) + " of " + symbol + ". Total: " + str(stock.shares))
            input("Press Enter to continue...")
            return
    print("Stock not found.")
    input("Press Enter to continue...")

# Sell Stocks (subtract from shares)
def sell_stock(stock_list):
    clear_screen()
    print("Sell Shares")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol + " ", end="")
    print("]")
    symbol = input("Which Stock?: ").upper().strip()
    for stock in stock_list:
        if stock.symbol == symbol:
            try:
                shares = float(input("How many shares to sell?: "))
            except ValueError:
                print("Shares must be a number.")
                input("Press Enter to continue...")
                return
            stock.sell(shares)
            print("Sold " + str(shares) + " of " + symbol + ". Total: " + str(stock.shares))
            input("Press Enter to continue...")
            return
    print("Stock not found.")
    input("Press Enter to continue...")

# Remove stock and all daily data
def delete_stock(stock_list):
    clear_screen()
    print("Delete Stock")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol + " ", end="")
    print("]")
    symbol = input("Which Stock to delete?: ").upper().strip()
    for stock in stock_list:
        if stock.symbol == symbol:
            stock_list.remove(stock)
            print("Deleted " + symbol)
            input("Press Enter to continue...")
            return
    print("Stock not found.")
    input("Press Enter to continue...")


# List stocks being tracked
def list_stocks(stock_list):
    clear_screen()
    print("Stock List")
    print("SYMBOL   NAME                SHARES")
    print("===================================")
    for stock in stock_list:
        print(stock.symbol.ljust(8) + " " + stock.name.ljust(20) + " " + str(stock.shares))
    input("Press Enter to continue...")

# Add Daily Stock Data
def add_stock_data(stock_list):
    clear_screen()
    print("Add Daily Stock Data")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol + " ", end="")
    print("]")
    symbol = input("Which Stock?: ").upper().strip()
    for stock in stock_list:
        if stock.symbol == symbol:
            print("Enter Date,Price,Volume - Example: 8/28/20,47.85,10550")
            print("Enter 0 when finished.")
            entry = input("Entry: ")
            while entry != "0":
                parts = entry.split(",")
                if len(parts) != 3:
                    print("Invalid entry. Use Date,Price,Volume format.")
                else:
                    try:
                        d = datetime.strptime(parts[0].strip(), "%m/%d/%y")
                        price = float(parts[1].strip())
                        volume = float(parts[2].strip())
                        stock.add_data(DailyData(d, price, volume))
                        print("Added.")
                    except ValueError:
                        print("Invalid entry. Check date or numbers.")
                entry = input("Entry: ")
            return
    print("Stock not found.")
    input("Press Enter to continue...")

# Display Report for All Stocks
def display_report(stock_list):
    clear_screen()
    print("Stock Report")
    for stock in stock_list:
        print("")
        print("Stock: " + stock.symbol + " - " + stock.name)
        print("Shares: " + str(stock.shares))
        if len(stock.DataList) == 0:
            print("*** No daily history.")
        else:
            print("- Date -    - Price -   - Volume -")
            print("==================================")
            for daily_data in stock.DataList:
                row = daily_data.date.strftime("%m/%d/%y") + "    "
                row += "${:0,.2f}".format(daily_data.close) + "   "
                row += str(daily_data.volume)
                print(row)
    print("")
    print("Report Complete")
    input("Press Enter to continue...")


# Display Chart
def display_chart(stock_list):
    clear_screen()
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol + " ", end="")
    print("]")
    symbol = input("Which stock do you want to use?: ").upper().strip()
    display_stock_chart(stock_list, symbol)

# Manage Data Menu
def manage_data(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Data")
        print("1 - Save to Database")
        print("2 - Load from Database")
        print("3 - Retrieve Data from Web")
        print("4 - Import from CSV File")
        print("0 - Exit Manage Data")
        option = input("Enter Menu Option: ")
        while option not in ["1","2","3","4","0"]:
            clear_screen()
            print("*** Invalid Option, Try again ***")
            print("1 - Save to Database")
            print("2 - Load from Database")
            print("3 - Retrieve Data from Web")
            print("4 - Import from CSV File")
            print("0 - Exit Manage Data")
            option = input("Enter Menu Option: ")
        if option == "1":
            stock_data.save_stock_data(stock_list)
            print("Data Saved to Database")
            input("Press Enter to continue...")
        elif option == "2":
            stock_data.load_stock_data(stock_list)
            sortStocks(stock_list)
            sortDailyData(stock_list)
            print("Data Loaded from Database")
            input("Press Enter to continue...")
        elif option == "3":
            retrieve_from_web(stock_list)
        elif option == "4":
            import_csv(stock_list)
        else:
            print("Returning to Main Menu")


# Get stock price and volume history from Yahoo! Finance using Web Scraping
def retrieve_from_web(stock_list):
    clear_screen()
    print("Retrieving Stock Data from Yahoo! Finance")
    if len(stock_list) == 0:
        print("No stocks in portfolio. Add stocks first.")
        input("Press Enter to continue...")
        return
    dateFrom = input("Enter Starting Date (m/d/yy): ").strip()
    dateTo = input("Enter Ending Date (m/d/yy): ").strip()
    try:
        count = stock_data.retrieve_stock_web(dateFrom, dateTo, stock_list)
        sortDailyData(stock_list)
        print("Records Retrieved: " + str(count))
    except Exception as e:
        print("Cannot Get Data from Web. Check Path for Chrome Driver.")
        print("Error: " + str(e))
    input("Press Enter to continue...")

# Import stock price and volume history from Yahoo! Finance using CSV Import
def import_csv(stock_list):
    clear_screen()
    print("Import CSV file from Yahoo! Finance")
    if len(stock_list) == 0:
        print("No stocks in portfolio. Add stocks first.")
        input("Press Enter to continue...")
        return
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol + " ", end="")
    print("]")
    symbol = input("Which Stock?: ").upper().strip()
    filename = input("Enter filename (full path): ").strip()
    if filename == "":
        print("Filename cannot be empty.")
        input("Press Enter to continue...")
        return
    if not path.exists(filename):
        print("File not found: " + filename)
        input("Press Enter to continue...")
        return
    try:
        rows = stock_data.import_stock_web_csv(stock_list, symbol, filename)
        sortDailyData(stock_list)
        if rows == 0:
            print("No rows imported. Check that the symbol matches a stock in your portfolio.")
        else:
            print("Rows Imported: " + str(rows))
    except Exception as e:
        print("Error importing CSV: " + str(e))
    input("Press Enter to continue...")

# Begin program
def main():
    #check for database, create if not exists
    if path.exists("stocks.db") == False:
        stock_data.create_database()
    stock_list = []
    main_menu(stock_list)

# Program Starts Here
if __name__ == "__main__":
    # execute only if run as a stand-alone script
    main()
