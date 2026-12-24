# Read Sales CSV

`read_csv.py` is a small pandas exercise that reads `sales.csv`, prints the first five rows, and reports the number of missing values in each column.

## Requirements

- Python 3
- pandas

Install pandas if needed:

```bash
python -m pip install pandas
```

## Run

Run the script from this directory; it locates `sales.csv` next to the script:

```bash
python read_csv.py
```

The output includes a preview of the sales data and a per-column count of missing values. The CSV columns are `Order_ID`, `Date`, `Product`, `Quantity`, `Unit_Price`, and `Region`.
