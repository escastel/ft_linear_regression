import pandas as pd
import warnings
import math
import sys

def print_error(msg: str):
    """Print an error message in red to stderr and exit with status 1."""
    print(f"\033[31mError: {msg}\033[0m", file=sys.stderr)
    sys.exit(1)

def print_warning(msg: str):
    """Print an warning message in yellow to stderr."""
    print(f"\033[33mWarning: {msg}\033[0m", file=sys.stderr)

def read_data(file: str = "data.csv") -> pd.DataFrame:
    """Read a CSV file into a DataFrame.

    Args:
        file: Path to the CSV file.

    Returns:
        The raw DataFrame, without validation.

    Exits the program with an error if the file cannot be read
    or is not a valid CSV.
    """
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

def to_number(raw, column: str):
    """Convert a raw cell value to float.

    Returns:
        (value, None) if valid, or (None, reason) if the cell is
        empty, not numeric, NaN or infinite.
    """
    if pd.isna(raw) or str(raw).strip() == "":
        return None, f"missing '{column}' value"
    try:
        value = float(raw)
    except (ValueError, TypeError):
        return None, f"'{column}' is not a number: '{raw}'"
    if math.isnan(value):
        return None, f"missing '{column}' value"
    if math.isinf(value):
        return None, f"'{column}' is infinite: '{raw}'"
    return value, None

def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Check columns and values, skipping invalid rows with a warning.

    Args:
        df: Raw DataFrame from read_data().

    Returns:
        A clean DataFrame with float 'km' and 'price' columns.

    Exits with an error if the columns are wrong, fewer than 2 rows
    remain, or all 'km' values are identical.
    """
    df.columns = df.columns.str.strip()

    if len(df.columns) != 2:
        print_error(f"expected 2 columns, found {len(df.columns)}: {list(df.columns)}")

    missing = {"km", "price"} - set(df.columns)
    if missing:
        print_error(f"missing column(s): {', '.join(sorted(missing))}")

    valid_rows = []
    for i, row in df.iterrows():
        problems = []

        km, reason = to_number(row["km"], "km")
        if reason:
            problems.append(reason)
        elif km < 0:
            problems.append(f"'km' must be >= 0 (got {row['km']})")

        price, reason = to_number(row["price"], "price")
        if reason:
            problems.append(reason)
        elif price <= 0:
            problems.append(f"'price' must be > 0 (got {row['price']})")

        if problems:
            print_warning(f"line {i + 2} skipped: {'; '.join(problems)}")
            continue
        valid_rows.append((km, price))

    df_clean = pd.DataFrame(valid_rows, columns=["km", "price"])

    if len(df_clean) < 2:
        print_error(f"need at least 2 valid rows to train, found {len(df_clean)}.")
    if df_clean["km"].min() == df_clean["km"].max():
        print_error("all 'km' values are identical, cannot fit a line.")

    return df_clean

if __name__ == "__main__":
    df = validate_data(read_data("data.csv"))
