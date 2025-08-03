import yfinance as yf
import pandas as pd
import os
import json
import logging
import datetime
from pathlib import Path

class YF_Downloader:
    symbols: list
    data: dict
    logger: logging.Logger

    def __init__(self):
        self.current_dir = Path(__file__).resolve().parent
        logs_dir = self.current_dir / 'Logs'
        logs_dir.mkdir(parents=True, exist_ok=True)
        current_datetime = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        log_path = logs_dir / f'donwloader_log_{current_datetime}.log'
        self.main_dir = self.current_dir.parent
        json_path = self.main_dir / 'settings.json'
        #Setup logger
        self.logger = logging.getLogger(__name__)
        logging.basicConfig(filename=log_path, level=logging.INFO)
        self.logger.info("Setup of logger completed")
        #Read list of symbols in the json file
        with open(json_path, 'r') as file:
            self.data = json.load(file)
            self.symbols = self.data["symbols"]
        self.logger.info("Json reading completed")
        self.logger.info(f"Json value: {self.data}")

    # Function to convert data into a format readable by the backtesting module
    def __format_for_backtesting(self, df):
        df = df[['Open', 'High', 'Low', 'Close', 'Volume']].dropna()
        df.reset_index(inplace=True) 
        df.rename(columns={'index': 'Date'}, inplace=True)
        return df


    def download_historical_data(self, start_date, end_date, interval_in):
        self.logger.info("Starting to download")
        # Defensive code
        if not isinstance(start_date, str) or not isinstance(end_date, str) or not isinstance(interval_in, str):
            raise TypeError("start_date, end_date and interval_in should be strings")
        
        output_folder = self.main_dir / f"HistoricalData/from_{start_date}_to_{end_date}_interval_{interval_in}"

        os.makedirs(output_folder, exist_ok=True)

        for symbol in self.symbols:
            self.logger.info(f"Downloading: {symbol}...")
            df = yf.download(symbol, start=start_date, end=end_date, interval=interval_in)

            if df.empty:
                self.logger.info(f"No data available for {symbol}.")
                continue

            df = self.__format_for_backtesting(df)

            file_name = f"{output_folder}/{symbol.replace('=', '').replace('/', '-')}.csv"
            df.to_csv(file_name, index=False)
            with open(file_name, 'r') as file:
                lines = file.readlines()

            del lines[1]

            with open(file_name, 'w') as file:
                file.writelines(lines)

            self.logger.info(f"Saved: {file_name}")

        self.logger.info("Download completed!")

while(1):
    downloader = YF_Downloader()
    print("Please make sure you defined the symbols you want the data downloaded in the file settings.json...")
    start_date = input("Enter start date (YYYY-MM-DD): ")
    end_date = input("Enter end date (YYYY-MM-DD): ")
    interval_in = input("Enter an interval: ")
    downloader.download_historical_data(start_date, end_date, interval_in)
    print("Download completed!")