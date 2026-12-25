"""Part D3: reusable pipeline: clean, check and summarize one raw orders file."""
import pandas as pd

RAW_FILE = "orders_raw.csv"  # change this one line to run another file
STORES_FILE = "dark_stores.csv"
SLA_MINUTES = 10


def clean(raw, stores):
    """Return raw without duplicates or test records, with city and cluster from stores."""
    out = raw.drop_duplicates()
    out = out[out["customer_id"] != "test_01"]
    return out.drop(columns="city").merge(
        stores, on="store_id", how="left", validate="many_to_one"
    )


def check(raw, cleaned):
    """Print the reconciliation and stop if the rows do not add up."""
    duplicates = int(raw.duplicated().sum())
    tests = int((raw.drop_duplicates()["customer_id"] == "test_01").sum())
    delivered = int((cleaned["status"] == "delivered").sum())
    cancelled = int((cleaned["status"] == "cancelled").sum())
    print("RECONCILIATION")
    print(f"raw {len(raw):,} - duplicates {duplicates} - tests {tests} = clean {len(cleaned):,}")
    print(f"clean {len(cleaned):,} = delivered {delivered:,} + cancelled {cancelled}")
    assert len(raw) - duplicates - tests == len(cleaned)
    assert delivered + cancelled == len(cleaned)
    assert cleaned["cluster"].notna().all()


def summarize(cleaned):
    """Print overall compliance, compliance by city and the worst cluster."""
    done = cleaned[cleaned["status"] == "delivered"]
    on_time = done["delivery_minutes"] <= SLA_MINUTES
    print("SUMMARY")
    print(f"Overall compliance: {on_time.mean() * 100:.2f}%")
    for city, value in on_time.groupby(done["city"]).mean().items():
        print(f"{city}: {value * 100:.2f}%")
    by_cluster = on_time.groupby(done["cluster"]).mean()
    print(f"Worst cluster: {by_cluster.idxmin()} ({by_cluster.min() * 100:.2f}%)")


if __name__ == "__main__":
    raw_orders = pd.read_csv(RAW_FILE)
    clean_orders = clean(raw_orders, pd.read_csv(STORES_FILE))
    check(raw_orders, clean_orders)
    summarize(clean_orders)
