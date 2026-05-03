# Summary: This module contains the user interface and logic for a graphical user interface version of the stock manager program.

from datetime import datetime
from os import path
from tkinter import *
from tkinter import ttk
from tkinter import messagebox, simpledialog, filedialog
import csv
import stock_data
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortStocks, sortDailyData

class StockApp:
    def __init__(self):
        self.stock_list = []
        #check for database, create if not exists
        if path.exists("stocks.db") == False:
            stock_data.create_database()

 # This section creates the user interface

        # Create Window
        self.root = Tk()
        self.root.title("Sudan Stock Manager")
        self.root.geometry("820x560")

        # Add Menubar
        self.menubar = Menu(self.root)

        # Add File Menu
        self.filemenu = Menu(self.menubar, tearoff=0)
        self.filemenu.add_command(label="Load", command=self.load)
        self.filemenu.add_command(label="Save", command=self.save)
        self.filemenu.add_separator()
        self.filemenu.add_command(label="Exit", command=self.root.quit)

        # Add Web Menu
        self.webmenu = Menu(self.menubar, tearoff=0)
        self.webmenu.add_command(label="Scrape Data from Yahoo! Finance...", command=self.scrape_web_data)
        self.webmenu.add_command(label="Import CSV From Yahoo! Finance...", command=self.importCSV_web_data)

        # Add Chart Menu
        self.chartmenu = Menu(self.menubar, tearoff=0)
        self.chartmenu.add_command(label="Show Chart", command=self.display_chart)

        # Add menus to window
        self.menubar.add_cascade(label="File", menu=self.filemenu)
        self.menubar.add_cascade(label="Web", menu=self.webmenu)
        self.menubar.add_cascade(label="Chart", menu=self.chartmenu)
        self.root.config(menu=self.menubar)

        # Add heading information
        self.headingLabel = Label(self.root, text="No Stock Selected", font=("Arial", 14, "bold"))
        self.headingLabel.pack(pady=5)

        # Container for list and tabs
        body = Frame(self.root)
        body.pack(fill=BOTH, expand=True, padx=5, pady=5)

        # Add stock list
        listFrame = Frame(body)
        listFrame.pack(side=LEFT, fill=Y, padx=5)
        Label(listFrame, text="Stocks").pack()
        self.stockList = Listbox(listFrame, width=12, height=20)
        self.stockList.pack(fill=Y, expand=True)
        self.stockList.bind("<<ListboxSelect>>", self.update_data)

        # Add Tabs
        self.tabs = ttk.Notebook(body)
        self.tabs.pack(side=RIGHT, fill=BOTH, expand=True)

        # Set Up Main Tab
        self.mainTab = Frame(self.tabs)
        self.tabs.add(self.mainTab, text="Main")

        addFrame = LabelFrame(self.mainTab, text="Add Stock")
        addFrame.pack(fill=X, padx=5, pady=5)
        Label(addFrame, text="Symbol:").grid(row=0, column=0, padx=3, pady=3, sticky=W)
        self.addSymbolEntry = Entry(addFrame, width=10)
        self.addSymbolEntry.grid(row=0, column=1, padx=3, pady=3)
        Label(addFrame, text="Name:").grid(row=0, column=2, padx=3, pady=3, sticky=W)
        self.addNameEntry = Entry(addFrame, width=18)
        self.addNameEntry.grid(row=0, column=3, padx=3, pady=3)
        Label(addFrame, text="Shares:").grid(row=1, column=0, padx=3, pady=3, sticky=W)
        self.addSharesEntry = Entry(addFrame, width=10)
        self.addSharesEntry.grid(row=1, column=1, padx=3, pady=3)
        Button(addFrame, text="Add Stock", command=self.add_stock).grid(row=1, column=3, padx=5, pady=3, sticky=W)

        updateFrame = LabelFrame(self.mainTab, text="Update Shares")
        updateFrame.pack(fill=X, padx=5, pady=5)
        Label(updateFrame, text="Shares:").grid(row=0, column=0, padx=3, pady=3, sticky=W)
        self.updateSharesEntry = Entry(updateFrame, width=8)
        self.updateSharesEntry.grid(row=0, column=1, padx=3, pady=3)
        Button(updateFrame, text="Buy", command=self.buy_shares).grid(row=0, column=2, padx=5, pady=3)
        Button(updateFrame, text="Sell", command=self.sell_shares).grid(row=0, column=3, padx=5, pady=3)

        deleteFrame = LabelFrame(self.mainTab, text="Delete Stock")
        deleteFrame.pack(fill=X, padx=5, pady=5)
        Button(deleteFrame, text="Delete Selected Stock", command=self.delete_stock).pack(padx=5, pady=5)

        dailyFrame = LabelFrame(self.mainTab, text="Add Daily Data")
        dailyFrame.pack(fill=X, padx=5, pady=5)
        Label(dailyFrame, text="Date m/d/yy:").grid(row=0, column=0, padx=3, pady=3, sticky=W)
        self.dailyDateEntry = Entry(dailyFrame, width=10)
        self.dailyDateEntry.grid(row=0, column=1, padx=3, pady=3)
        Label(dailyFrame, text="Price:").grid(row=0, column=2, padx=3, pady=3, sticky=W)
        self.dailyPriceEntry = Entry(dailyFrame, width=10)
        self.dailyPriceEntry.grid(row=0, column=3, padx=3, pady=3)
        Label(dailyFrame, text="Volume:").grid(row=1, column=0, padx=3, pady=3, sticky=W)
        self.dailyVolumeEntry = Entry(dailyFrame, width=12)
        self.dailyVolumeEntry.grid(row=1, column=1, padx=3, pady=3)
        Button(dailyFrame, text="Add", command=self.add_daily_data).grid(row=1, column=3, padx=5, pady=3, sticky=W)

        # Setup History Tab
        self.historyTab = Frame(self.tabs)
        self.tabs.add(self.historyTab, text="History")
        self.dailyDataList = Text(self.historyTab, wrap=NONE)
        historyScroll = Scrollbar(self.historyTab, command=self.dailyDataList.yview)
        self.dailyDataList.configure(yscrollcommand=historyScroll.set)
        historyScroll.pack(side=RIGHT, fill=Y)
        self.dailyDataList.pack(fill=BOTH, expand=True)

        # Setup Report Tab
        self.reportTab = Frame(self.tabs)
        self.tabs.add(self.reportTab, text="Report")
        self.stockReport = Text(self.reportTab, wrap=NONE)
        reportScroll = Scrollbar(self.reportTab, command=self.stockReport.yview)
        self.stockReport.configure(yscrollcommand=reportScroll.set)
        reportScroll.pack(side=RIGHT, fill=Y)
        self.stockReport.pack(fill=BOTH, expand=True)

        ## Call MainLoop
        self.root.mainloop()

# This section provides the functionality

    # Helper to grab the selected symbol or None
    def _get_selected_symbol(self):
        selection = self.stockList.curselection()
        if len(selection) == 0:
            return None
        return self.stockList.get(selection)

    # Load stocks and history from database.
    def load(self):
        self.stockList.delete(0,END)
        stock_data.load_stock_data(self.stock_list)
        sortStocks(self.stock_list)
        for stock in self.stock_list:
            self.stockList.insert(END,stock.symbol)
        if len(self.stock_list) > 0:
            self.stockList.selection_clear(0,END)
            self.stockList.selection_set(0)
            self.stockList.activate(0)
            self.display_stock_data()
        messagebox.showinfo("Load Data","Data Loaded")

    # Save stocks and history to database.
    def save(self):
        stock_data.save_stock_data(self.stock_list)
        messagebox.showinfo("Save Data","Data Saved")

    # Refresh history and report tabs
    def update_data(self, evt):
        self.display_stock_data()

    # Display stock price and volume history.
    def display_stock_data(self):
        symbol = self._get_selected_symbol()
        if symbol is None:
            return
        for stock in self.stock_list:
            if stock.symbol == symbol:
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"
                self.dailyDataList.delete("1.0",END)
                self.stockReport.delete("1.0",END)
                self.dailyDataList.insert(END,"- Date -   - Price -   - Volume -\n")
                self.dailyDataList.insert(END,"=================================\n")
                for daily_data in stock.DataList:
                    row = daily_data.date.strftime("%m/%d/%y") + "   " +  '${:0,.2f}'.format(daily_data.close) + "   " + str(daily_data.volume) + "\n"
                    self.dailyDataList.insert(END,row)

                #display report
                self.stockReport.insert(END,"Stock Report\n")
                self.stockReport.insert(END,"=================================\n")
                self.stockReport.insert(END,"Symbol: " + stock.symbol + "\n")
                self.stockReport.insert(END,"Name:   " + stock.name + "\n")
                self.stockReport.insert(END,"Shares: " + str(stock.shares) + "\n")
                self.stockReport.insert(END,"\n")
                if len(stock.DataList) == 0:
                    self.stockReport.insert(END,"*** No daily history.\n")
                else:
                    self.stockReport.insert(END,"- Date -    - Price -   - Volume -\n")
                    self.stockReport.insert(END,"==================================\n")
                    for daily_data in stock.DataList:
                        row = daily_data.date.strftime("%m/%d/%y") + "    "
                        row += "${:0,.2f}".format(daily_data.close) + "   "
                        row += str(daily_data.volume) + "\n"
                        self.stockReport.insert(END,row)
                self.stockReport.insert(END,"\nReport Complete\n")


    # Add new stock to track.
    def add_stock(self):
        symbol = self.addSymbolEntry.get().upper().strip()
        name = self.addNameEntry.get().strip()
        sharesText = self.addSharesEntry.get().strip()
        if symbol == "" or name == "" or sharesText == "":
            messagebox.showerror("Add Stock","Symbol, Name, and Shares are required.")
            return
        for stock in self.stock_list:
            if stock.symbol == symbol:
                messagebox.showerror("Add Stock","Stock already exists.")
                return
        try:
            shares = float(sharesText)
        except ValueError:
            messagebox.showerror("Add Stock","Shares must be a number.")
            return
        new_stock = Stock(symbol,name,shares)
        self.stock_list.append(new_stock)
        self.stockList.insert(END,symbol)
        self.addSymbolEntry.delete(0,END)
        self.addNameEntry.delete(0,END)
        self.addSharesEntry.delete(0,END)
        newIndex = self.stockList.size() - 1
        self.stockList.selection_clear(0,END)
        self.stockList.selection_set(newIndex)
        self.stockList.activate(newIndex)
        self.display_stock_data()
        messagebox.showinfo("Add Stock","Stock " + symbol + " added.")

    # Buy shares of stock.
    def buy_shares(self):
        symbol = self._get_selected_symbol()
        if symbol is None:
            messagebox.showerror("Buy Shares","Select a stock first.")
            return
        try:
            shares = float(self.updateSharesEntry.get())
        except ValueError:
            messagebox.showerror("Buy Shares","Shares must be a number.")
            return
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.buy(shares)
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"
        self.display_stock_data()
        messagebox.showinfo("Buy Shares","Shares Purchased")
        self.updateSharesEntry.delete(0,END)

    # Sell shares of stock.
    def sell_shares(self):
        symbol = self._get_selected_symbol()
        if symbol is None:
            messagebox.showerror("Sell Shares","Select a stock first.")
            return
        try:
            shares = float(self.updateSharesEntry.get())
        except ValueError:
            messagebox.showerror("Sell Shares","Shares must be a number.")
            return
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.sell(shares)
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"
        self.display_stock_data()
        messagebox.showinfo("Sell Shares","Shares Sold")
        self.updateSharesEntry.delete(0,END)

    # Remove stock and all history from being tracked.
    def delete_stock(self):
        symbol = self._get_selected_symbol()
        if symbol is None:
            messagebox.showerror("Delete Stock","Select a stock first.")
            return
        for stock in self.stock_list:
            if stock.symbol == symbol:
                self.stock_list.remove(stock)
                break
        index = self.stockList.curselection()[0]
        self.stockList.delete(index)
        self.dailyDataList.delete("1.0",END)
        self.stockReport.delete("1.0",END)
        self.headingLabel['text'] = "No Stock Selected"
        messagebox.showinfo("Delete Stock","Deleted " + symbol)

    # Add a daily data entry from the Main tab.
    def add_daily_data(self):
        symbol = self._get_selected_symbol()
        if symbol is None:
            messagebox.showerror("Add Daily Data","Select a stock first.")
            return
        dateText = self.dailyDateEntry.get().strip()
        priceText = self.dailyPriceEntry.get().strip()
        volumeText = self.dailyVolumeEntry.get().strip()
        try:
            d = datetime.strptime(dateText,"%m/%d/%y")
            price = float(priceText)
            volume = float(volumeText)
        except ValueError:
            messagebox.showerror("Add Daily Data","Check date format m/d/yy and numbers.")
            return
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.add_data(DailyData(d,price,volume))
                sortDailyData([stock])
        self.dailyDateEntry.delete(0,END)
        self.dailyPriceEntry.delete(0,END)
        self.dailyVolumeEntry.delete(0,END)
        self.display_stock_data()

    # Get data from web scraping.
    def scrape_web_data(self):
        if len(self.stock_list) == 0:
            messagebox.showerror("Scrape Data","Add stocks before scraping.")
            return
        dateFrom = simpledialog.askstring("Starting Date","Enter Starting Date (m/d/yy)")
        dateTo = simpledialog.askstring("Ending Date","Enter Ending Date (m/d/yy)")
        if dateFrom is None or dateTo is None:
            return
        try:
            count = stock_data.retrieve_stock_web(dateFrom,dateTo,self.stock_list)
            sortDailyData(self.stock_list)
        except Exception as e:
            messagebox.showerror("Cannot Get Data from Web","Check Path for Chrome Driver.\n" + str(e))
            return
        self.display_stock_data()
        messagebox.showinfo("Get Data From Web","Data Retrieved. Records: " + str(count))

    # Import CSV stock history file.
    def importCSV_web_data(self):
        symbol = self._get_selected_symbol()
        if symbol is None:
            messagebox.showerror("Import CSV","Select a stock first.")
            return
        filename = filedialog.askopenfilename(title="Select " + symbol + " File to Import",filetypes=[('Yahoo Finance! CSV','*.csv')])
        if filename != "":
            try:
                count = stock_data.import_stock_web_csv(self.stock_list,symbol,filename)
                sortDailyData(self.stock_list)
            except Exception as e:
                messagebox.showerror("Import CSV","Error importing CSV: " + str(e))
                return
            self.display_stock_data()
            messagebox.showinfo("Import Complete",symbol + " Import Complete. Rows: " + str(count))

    # Display stock price chart.
    def display_chart(self):
        symbol = self._get_selected_symbol()
        if symbol is None:
            messagebox.showerror("Show Chart","Select a stock first.")
            return
        display_stock_chart(self.stock_list,symbol)


def main():
        app = StockApp()


if __name__ == "__main__":
    # execute only if run as a script
    main()
