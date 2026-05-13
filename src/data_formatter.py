import pandas as pd

def load_dataset(file_path):
    df = pd.read_csv(file_path)
    df["Revenue"] = df["Earnings/Share"] * 1000
    return df


def convert_to_text(df):
    documents = []

    for _, row in df.iterrows():
        text = f"""
        {row['Name']} is a company in the {row['Sector']} sector.
        Its stock price is {row['Price']} dollars.
        The P/E ratio is {row['Price/Earnings']}.
        The earnings per share is {row['Earnings/Share']}.
        The market capitalization is {row['Market Cap']}.
        The EBITDA is {row['EBITDA']}.
        """

        documents.append(text.strip())

    return documents