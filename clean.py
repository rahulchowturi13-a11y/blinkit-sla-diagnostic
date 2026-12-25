"""Part A1: clean orders_raw.csv and print the reconciliation table."""
import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"
CLEAN_FILE = "orders_clean.csv"


def main():
    """Remove duplicates and test records, fix the city, and save the clean file."""
    raw = pd.read_csv(RAW_FILE)
    stores = pd.read_csv(STORES_FILE)

    no_dups = raw.drop_duplicates()
    no_tests = no_dups[no_dups["customer_id"] != "test_01"]
    clean = no_tests.drop(columns="city").merge(
        stores, on="store_id", how="left", validate="many_to_one"
    )
    clean.to_csv(CLEAN_FILE, index=False)

    table = [
        ("Raw rows", len(raw)),
        ("Duplicates removed", len(raw) - len(no_dups)),
        ("Test records removed", len(no_dups) - len(no_tests)),
        ("Clean rows", len(clean)),
        ("Cancelled", int((clean["status"] == "cancelled").sum())),
        ("Delivered", int((clean["status"] == "delivered").sum())),
    ]
    for name, value in table:
        print(f"{name:<22}{value:>8,}")
    print("City values:", sorted(clean["city"].unique()))


if __name__ == "__main__":
    main()
