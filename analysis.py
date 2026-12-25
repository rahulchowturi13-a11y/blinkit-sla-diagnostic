"""Parts A2 to E3: run every SQL file and print every pandas result used in the README."""
import glob
import math
import sqlite3

import pandas as pd

SLA_MINUTES = 10
DAY_PARTS = {"Morning": (7, 10), "Midday": (11, 14), "Afternoon": (15, 18),
             "Evening": (19, 21), "Night": (22, 23)}


def show(title, table):
    """Print a titled table."""
    print(f"\n=== {title} ===")
    print(table.to_string(index=False) if isinstance(table, pd.DataFrame) else table)


def load_delivered():
    """Return delivered orders with late, hour, week and day_part columns."""
    df = pd.read_csv("orders_clean.csv", parse_dates=["order_ts"])
    df = df[df["status"] == "delivered"].copy()
    df["late"] = df["delivery_minutes"] > SLA_MINUTES
    df["hour"] = df["order_ts"].dt.hour
    df["week"] = (df["order_ts"].dt.normalize() - pd.Timestamp("2026-11-02")).dt.days // 7 + 1
    for name, (first, last) in DAY_PARTS.items():
        df.loc[df["hour"].between(first, last), "day_part"] = name
    df["city_category"] = df["city"] + " | " + df["category"]
    return df


def run_sql_files():
    """Run each file in sql/ on an in-memory copy of orders_clean and return the results."""
    con = sqlite3.connect(":memory:")
    pd.read_csv("orders_clean.csv").to_sql("orders_clean", con, index=False)
    results = {}
    for path in sorted(glob.glob("sql/*.sql")):
        with open(path) as handle:
            results[path] = pd.read_sql_query(handle.read(), con)
        show(path, results[path])
    return results


def segment_table(df, column):
    """Return orders, late orders, compliance and excess late orders per segment."""
    out = df.groupby(column)["late"].agg(orders="size", late_orders="sum").reset_index()
    out["compliance_pct"] = (100 * (1 - out["late_orders"] / out["orders"])).round(2)
    out["excess_late"] = (out["late_orders"] - out["orders"] * df["late"].mean()).round(1)
    return out.sort_values("excess_late", ascending=False)


def gap_ci(segment, comparison):
    """Return the gap in mean minutes and its 95% confidence interval."""
    a, b = segment["delivery_minutes"], comparison["delivery_minutes"]
    gap = a.mean() - b.mean()
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return gap, gap - 1.96 * se, gap + 1.96 * se


def main():
    """Print all results in task order."""
    df = load_delivered()
    minutes = df["delivery_minutes"]
    sql = run_sql_files()

    show("A2 <= 10 versus < 10", pd.DataFrame({
        "rule": ["<= 10", "< 10"],
        "compliance_pct": [round(100 * (minutes <= 10).mean(), 2), round(100 * (minutes < 10).mean(), 2)],
        "on_time": [int((minutes <= 10).sum()), int((minutes < 10).sum())]}))
    print("Orders at exactly 10.0 minutes:", int((minutes == 10).sum()))

    overall = round(100 * (1 - df["late"].mean()), 2)
    by_city = (100 * (1 - df.groupby("city")["late"].mean())).round(2)
    assert overall == sql["sql/01_overall.sql"]["compliance_pct"][0]
    assert by_city.tolist() == sql["sql/02_by_city.sql"]["compliance_pct"].tolist()
    show("A3 pandas agrees with SQL", f"overall {overall}  " + "  ".join(f"{c} {v}" for c, v in by_city.items()))

    show("B3 by category", segment_table(df, "category").sort_values("compliance_pct"))
    evening = df["day_part"].eq("Evening").map({True: "Evening", False: "Other hours"})
    pct = lambda late: round(100 * (1 - late.mean()), 2)
    show("B3 category x city", df.pivot_table(index="category", columns="city", values="late", aggfunc=pct).reset_index())
    show("B3 category x evening", df.pivot_table(index="category", columns=evening, values="late", aggfunc=pct).reset_index())
    show("B3 evening share of orders by category (%)",
         (100 * df["day_part"].eq("Evening").groupby(df["category"]).mean()).round(1).reset_index(name="evening_pct"))

    for family in ("day_part", "cluster", "city_category"):
        show(f"B4 {family}", segment_table(df, family))

    df["is_whitefield"] = df["cluster"].eq("Whitefield")
    show("B4 mean distance (km) by cluster", df.groupby("cluster")["distance_km"].mean().round(2).reset_index())
    show("B4 mean distance (km), Whitefield versus the rest",
         df.groupby("is_whitefield")["distance_km"].mean().round(2).reset_index())

    rows = []
    fv = "Fruits & Vegetables"
    mumbai = df[df["city"] == "Mumbai"]
    ice, grocery = df[df["category"] == "Ice Cream & Frozen"], df[df["category"] == "Grocery & Staples"]
    pairs = [
        ("Evening vs other day-parts", df[df.day_part == "Evening"], df[df.day_part != "Evening"]),
        ("Whitefield vs other clusters", df[df.cluster == "Whitefield"], df[df.cluster != "Whitefield"]),
        ("Mumbai F&V vs other Mumbai categories", mumbai[mumbai.category == fv], mumbai[mumbai.category != fv]),
        ("Ice Cream vs Grocery, all hours", ice, grocery),
        ("Ice Cream vs Grocery, outside Evening", ice[ice.day_part != "Evening"], grocery[grocery.day_part != "Evening"]),
    ]
    for name, seg, comp in pairs:
        gap, low, high = gap_ci(seg, comp)
        rows.append([name, len(seg), len(comp), round(gap, 2), round(low, 2), round(high, 2), low <= 0 <= high])
    show("B5 confidence intervals (minutes)", pd.DataFrame(
        rows, columns=["comparison", "n_segment", "n_comparison", "gap", "ci_low", "ci_high", "includes_zero"]))

    raw = pd.read_csv("orders_raw.csv")
    show("D2 evidence", "\n".join([
        f"unique real orders: {raw[raw.customer_id != 'test_01'].order_id.nunique():,}",
        f"rows spelled exactly 'Mumbai' and delivered (raw): {((raw.city == 'Mumbai') & (raw.status == 'delivered')).sum():,}",
        f"same, after removing duplicates: {((raw.drop_duplicates().city == 'Mumbai') & (raw.drop_duplicates().status == 'delivered')).sum():,}",
        f"Mumbai delivered after cleaning: {len(mumbai):,}",
        f"columns: {', '.join(raw.columns)}",
        f"mean minutes {minutes.mean():.2f}, median {minutes.median():.1f}, late {100 * df.late.mean():.2f}%",
        f"raw rows at 1.0 minute that are test records: {((raw.delivery_minutes == 1.0) & (raw.customer_id == 'test_01')).sum()}",
        f"raw rows at 1.0 minute from real customers: {((raw.delivery_minutes == 1.0) & (raw.customer_id != 'test_01')).sum()}",
        f"fastest real delivery: {minutes.min()}",
    ]))
    show("D2 cluster compliance week 1 and week 4", (100 * (1 - df.pivot_table(
        index="cluster", columns="week", values="late", aggfunc="mean")))[[1, 4]].round(2).reset_index())


if __name__ == "__main__":
    main()
