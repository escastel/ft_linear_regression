import pandas as pd
import warnings
import sys

def print_error(msg: str):
    print(f"\033[31mError: {msg}\033[0m", file=sys.stderr)
    sys.exit(1)

def read_data(file: str = "data.csv"):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", pd.errors.ParserWarning)
            return pd.read_csv(file, encoding="utf-8", skipinitialspace=True, index_col=False)
    except FileNotFoundError:
        print_error(f"'{file}' does not exist.")
    except IsADirectoryError:
        print_error(f"'{file}' is a directory.")
    except UnicodeDecodeError:
        print_error(f"'{file}' is not UTF-8 encoded.")
    except PermissionError:
        print_error(f"permission denied: '{file}'.")
    except pd.errors.EmptyDataError:
        print_error(f"'{file}' is empty.")
    except pd.errors.ParserError:
        print_error(f"'{file}' is not a valid CSV (inconsistent number of fields).")
    except pd.errors.ParserWarning:
        print_error(f"'{file}': some rows have more fields than the header.")
    except Exception as e:
        print_error(f"unexpected error reading '{file}': {e}")

def validate_data(df: pd.DataFrame):
    df.columns = df.columns.str.strip()

    if len(df.columns) != 2:
        print_error(f"expected 2 columns, found {len(df.columns)}: {list(df.columns)}")

    missing = {"km", "price"} - set(df.columns)
    if missing:
        print_error(f"missing column(s): {', '.join(missing)}")
    
    #if list(df.columns) != ["km", "price"]:
    #    print_error("the order of the columns are not valid.")

    

if __name__ == "__main__":
    df = read_data("data.csv")
    validate_data(df)
