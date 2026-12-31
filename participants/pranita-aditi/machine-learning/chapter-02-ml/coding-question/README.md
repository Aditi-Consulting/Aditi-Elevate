# Pandas Sales Data Inspector

## Assigned Question

> **Coding Question**
>
> Using Pandas, write code to:
>
> - Load a CSV file named `sales.csv`.
> - Display the first five rows.
> - Show the number of missing values in each column.

### Requirements derived from the question

| Item | Value |
| --- | --- |
| Input | A CSV file. This submission supplies `src/sales.csv`. |
| Output | The first five rows and the count of missing values per column, printed to stdout. |
| Constraint | A missing file must be handled, not crash. This program prints `File not found`. |

## Project Description

This Python program uses Pandas to load `sales.csv` into a DataFrame, displays its first five rows, and reports how many missing values each column contains.

## Project Structure

```text
coding-question/
│
├── README.md
└── src/
    ├── coding-question.py
    └── sales.csv
```

## Sample Input (`sales.csv`)

```text
Region,Country,Item Type,Sales Channel,Order Priority,Order Date,Order ID,Ship Date,Units Sold,Unit Price,Unit Cost,Total Revenue,Total Cost,Total Profit
Australia and Oceania,Tuvalu,Baby Food,Offline,H,5/28/2010,669165933,6/27/2010,9925,255.28,159.42,2533654.00,1582243.50,951410.50
Central America and the Caribbean,Grenada,Cereal,Online,C,8/22/2012,963881480,9/15/2012,2804,205.70,117.11,576782.80,328376.44,248406.36
...
```

## How to Run the Program

1. Make sure Python is installed on your system.
2. Install Pandas:

```bash
pip install pandas
```

3. Run the script from any directory, since it locates `sales.csv` relative to itself:

```bash
python chapter-02-ml/coding-question/src/coding-question.py
```

## Expected Output

```text
First five rows:
                              Region                Country        Item Type Sales Channel Order Priority Order Date   Order ID  Ship Date  Units Sold  Unit Price  Unit Cost  Total Revenue  \
0              Australia and Oceania                 Tuvalu        Baby Food       Offline              H  5/28/2010  669165933  6/27/2010        9925      255.28     159.42     2533654.00
1  Central America and the Caribbean                Grenada           Cereal        Online              C  8/22/2012  963881480  9/15/2012        2804      205.70     117.11      576782.80
2                             Europe                 Russia  Office Supplies       Offline              L   5/2/2014  341417157   5/8/2014        1779      651.21     524.96     1158502.59
3                 Sub-Saharan Africa  Sao Tome and Principe           Fruits        Online              C  6/20/2014  514321792   7/5/2014        8102        9.33       6.92       75591.66
4                 Sub-Saharan Africa                 Rwanda  Office Supplies       Offline              L   2/1/2013  115456712   2/6/2013        5062      651.21     524.96     3296425.02

   Total Cost  Total Profit
0  1582243.50     951410.50
1   328376.44     248406.36
2   933903.84     224598.75
3    56065.84      19525.82
4  2657347.52     639077.50

Missing values in each column:
Region            0
Country           0
Item Type         0
Sales Channel     0
Order Priority    0
Order Date        0
Order ID          0
Ship Date         0
Units Sold        0
Unit Price        0
Unit Cost         0
Total Revenue     0
Total Cost        0
Total Profit      0
dtype: int64
```

The missing-value counts are all `0` because the supplied `sales.csv` has no empty cells.

Because the program raises Pandas' `display.max_columns` and `display.width`
limits, all fourteen columns are printed rather than collapsed into a `...`; the
last two wrap onto a continuation block.

## Exception Handling

If the `sales.csv` file is missing, the program displays:

```text
File not found
```

This is handled using the `FileNotFoundError` exception.

## Python Concepts Used

- Pandas `read_csv()` function
- `pd.set_option()` to print every column instead of truncating
- DataFrame `head()` method
- `isnull()` and `sum()` methods
- `pathlib.Path`
- `try-except` block
- `FileNotFoundError`

## Conclusion

This program demonstrates how to load a CSV file with Pandas, preview its first rows, and check each column for missing values.
