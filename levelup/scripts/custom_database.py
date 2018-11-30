import json
import pandas as pd


class CSVDatabase:

    def __init__(self, db_path, **kwargs):
        self.db_path = db_path
        self.df = pd.read_csv(db_path, **kwargs)
    
    def __len__(self):
        return len(self.df)

    def append(self, another_df):
        self.df = self.df.append(another_df, sort=False)

    def write(self, index=False):
        self.df.to_csv(self.db_path, index=index)
    
    def append_and_write(self, another_df, index=False):
        self.append(another_df)
        self.write(index=index)

class JSONDatabase:

    def __init__(self, db_path, wrapper=None):
        self.db_path = db_path
        with open(self.db_path, 'rb') as infile:
            self.json = json.load(infile)
        if wrapper:
            self.json = wrapper(self.json)
    
    def __len__(self):
        return len(self.json)
    
    def write(self):
        with open(self.db_path, 'wb') as outfile:
            json.dump(self.json, outfile)