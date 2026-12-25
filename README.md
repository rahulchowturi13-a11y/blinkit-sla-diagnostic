# Blinkit: Quick-Commerce Delivery SLA Diagnostic

Four weeks of synthetic orders (2 to 29 November 2026), 16 dark stores, 8 clusters, 2 cities. An order is on time when `delivery_minutes <= 10`.

**Run order** (Python 3 and pandas):

```
python make_data.py
python clean.py
python pipeline.py
python analysis.py
```

`analysis.py` runs every file in `sql/` on SQLite and prints every number used below. Its full output is at the end.

## Part A: Clean data and the baseline

### A1. Clean the data

```
Raw rows                20,702
Duplicates removed         240
Test records removed        30
Clean rows              20,432
Cancelled                  660
Delivered               19,772
City values: ['Bengaluru', 'Mumbai']
```

What would go wrong if a step were skipped:

- Duplicates: 240 orders would be counted twice, so order totals, late counts and excess late orders would all be too high.
- Test records: 30 fake deliveries of 1.0 minute would count as on time, which raises compliance and makes 1.0 minute look like the fastest delivery.
- City fix through the store table: each city would split into several spellings, so a filter on "Mumbai" would find only a third of its delivered orders (3,380 raw rows, against 9,947 orders after cleaning).

### A2. KPI card

| Field | SLA Compliance |
| --- | --- |
| Name | SLA Compliance |
| Definition | Share of delivered orders that reach the doorstep within 10 minutes of ordering |
| Question Answered | Are we keeping the 10-minute promise? |
| Formula | on-time delivered orders / delivered orders |
| Counted On | Delivered orders only; cancelled orders, duplicates and test records are excluded |
| Cut By | City, cluster, day-part, category, week |
| Target | 90% in every city |
| Starting Point | 84.26% overall, 2 to 29 November 2026 |
| Owner | Regional operations director |
| Source | orders_clean.csv, built by clean.py |

| Rule | On-time orders | Compliance |
| --- | --- | --- |
| `<= 10` | 16,659 | 84.26% |
| `< 10` | 16,486 | 83.38% |

173 delivered orders sit at exactly 10.0 minutes. The published version is `<= 10`, because the promise is "within 10 minutes" and a 10.0-minute delivery keeps it. The one symbol moves the result by 0.88 points, so two teams using different symbols would report different figures from the same data.

### A3. Baseline in SQL

| Cut | Orders | On time | Compliance |
| --- | --- | --- | --- |
| Overall | 19,772 | 16,659 | 84.26% |
| Bengaluru | 9,825 | 8,343 | 84.92% |
| Mumbai | 9,947 | 8,316 | 83.60% |
| Week 1 | 4,936 | 4,270 | 86.51% |
| Week 2 | 4,960 | 4,242 | 85.52% |
| Week 3 | 4,935 | 4,132 | 83.73% |
| Week 4 | 4,941 | 4,015 | 81.26% |

Queries: `sql/01_overall.sql`, `sql/02_by_city.sql`, `sql/03_by_week.sql`. `analysis.py` recomputes the overall and by-city figures in pandas and stops with an error if they differ from SQL. They agree.

### A4. Stakeholders

| | Low influence | High influence |
| --- | --- | --- |
| **High interest** | Dark-store managers: keep informed with their own store's figures | Regional operations director and city operations heads: work closely, agree targets and actions |
| **Low interest** | Data team: monitor, agree definitions and refresh | Finance: keep satisfied with the cost of each action |

| Ask | Need | Build |
| --- | --- | --- |
| "Find out where the misses come from" | Know which few segments cause most late orders, so effort goes there first | Segment diagnosis, a regional dashboard plan and a decision memo |

The regional operations director needs to review SLA compliance by day-part, cluster and category weekly so that staff and stock changes go to the segments causing the most late orders.

## Part B: Segment and diagnose

### B1. By time of day

| Day-part | Orders | Late | Compliance |
| --- | --- | --- | --- |
| Morning 07-10 | 3,509 | 274 | 92.19% |
| Midday 11-14 | 3,253 | 240 | 92.62% |
| Afternoon 15-18 | 3,739 | 268 | 92.83% |
| Evening 19-21 | 7,387 | 2,197 | 70.26% |
| Night 22-23 | 1,884 | 134 | 92.89% |

Every day-part except Evening is above the 90% target; Evening is at 70.26% and holds 2,197 of the 3,113 late orders.

### B2. By dark-store cluster

| City | Cluster | Orders | Late | Compliance | Worst rank |
| --- | --- | --- | --- | --- | --- |
| Bengaluru | Whitefield | 2,478 | 633 | 74.46% | 1 |
| Bengaluru | Koramangala | 2,473 | 289 | 88.31% | 2 |
| Bengaluru | Indiranagar | 2,399 | 276 | 88.50% | 3 |
| Bengaluru | HSR Layout | 2,475 | 284 | 88.53% | 4 |
| Mumbai | Lower Parel | 2,534 | 420 | 83.43% | 1 |
| Mumbai | Andheri West | 2,466 | 404 | 83.62% | 2 |
| Mumbai | Powai | 2,460 | 402 | 83.66% | 3 |
| Mumbai | Bandra | 2,487 | 405 | 83.72% | 4 |

Whitefield stands apart, almost 14 points below the next Bengaluru cluster, while the Mumbai ranks are not meaningful because all four clusters sit within 0.29 points of each other.

### B3. By category

| Category | Orders | Late | Compliance |
| --- | --- | --- | --- |
| Fruits & Vegetables | 3,874 | 772 | 80.07% |
| Ice Cream & Frozen | 2,387 | 404 | 83.07% |
| Personal Care & Household | 1,877 | 285 | 84.82% |
| Grocery & Staples | 5,429 | 784 | 85.56% |
| Dairy & Bakery | 2,912 | 409 | 85.95% |
| Snacks & Beverages | 3,293 | 459 | 86.06% |

| Two weakest | Bengaluru | Mumbai | Evening | Other hours |
| --- | --- | --- | --- | --- |
| Fruits & Vegetables | 85.99% | 74.34% | 61.35% | 88.77% |
| Ice Cream & Frozen | 81.89% | 84.23% | 72.34% | 93.67% |

The Fruits & Vegetables weakness survives the time split (lowest in both Evening and other hours) but not the city split, because it exists only in Mumbai. The Ice Cream & Frozen weakness does not survive the time split: in each time group it is level with the other categories, and it looks weak overall only because 49.7% of its orders fall in the Evening, against 31.7% to 37.8% for the others.

### B4. Top 3 bottleneck patterns

Excess late orders = late orders in the segment - orders in the segment x overall late rate (15.74%). The largest from each family, ranked:

| Rank | Segment | Orders | Compliance | Excess late orders | Pattern |
| --- | --- | --- | --- | --- | --- |
| 1 | Evening (19-21) | 7,387 | 70.26% | 1,034.0 | About 3 in 10 evening orders are late, in the busiest day-part |
| 2 | Whitefield | 2,478 | 74.46% | 242.9 | One cluster is late far more often than the other seven |
| 3 | Mumbai, Fruits & Vegetables | 1,968 | 74.34% | 195.1 | One category is late in Mumbai but not in Bengaluru |

The three segments overlap (a Whitefield order can also be an Evening order), so their excess figures must not be added together.

- **Hypothesis** for Evening: orders arrive faster than stores can pick and dispatch them. 37.4% of orders fall in these 3 of the 17 trading hours. Hourly staff and rider rosters would test this.
- **Hypothesis** for Whitefield: its customers live further from the store. The mean distance is 1.65 km, against 0.92 km for the other clusters. Comparing orders of equal distance would test this.
- **Hypothesis** for Mumbai Fruits & Vegetables: Mumbai stores take extra time to weigh, check or pack fresh produce. Timing the packing step in both cities would test this.

### B5. Evidence check

| Comparison | n | n (comparison) | Gap in mean minutes | 95% CI | Includes zero |
| --- | --- | --- | --- | --- | --- |
| Evening vs other day-parts | 7,387 | 12,385 | 2.08 | 2.00 to 2.15 | No |
| Whitefield vs other clusters | 2,478 | 17,294 | 1.34 | 1.23 to 1.45 | No |
| Mumbai F&V vs other Mumbai categories | 1,968 | 7,979 | 1.33 | 1.20 to 1.45 | No |
| Ice Cream vs Grocery, all hours | 2,387 | 5,429 | 0.23 | 0.10 to 0.36 | No |
| Ice Cream vs Grocery, outside Evening | 1,201 | 3,441 | -0.11 | -0.25 to 0.02 | Yes |

All three patterns are slower than their comparison group by more than chance would explain. Ice Cream & Frozen looks 0.23 minutes slower over all hours, but outside the Evening the interval includes zero, so it is not a bottleneck of its own; it is ordered more in the Evening, when everything is slow.

## Part C: Dashboard specification

See `dashboard_spec.md`.

## Part D: AI-assisted analysis with verification

### D1. First-read prompt

**Task:** Give a first read of the file orders_raw.csv.

**Context:** One row per order record. Columns: order_id, customer_id, store_id, city, category, status (text); order_ts (date-time); items, order_value_inr (integers); distance_km, delivery_minutes (decimals). status is delivered or cancelled; cancelled orders have a blank delivery_minutes. An order is on time when it is delivered and delivery_minutes <= 10.

**Constraints:** Use only the listed columns. Compute every number with code. List assumptions instead of guessing. If a number cannot be computed from these columns, say so. Do not explain causes.

**Format:**
1. Rows, columns, date range.
2. Column profile: type, blanks, distinct values, minimum, maximum.
3. Quality issues, each with a row count (duplicates, spelling variants, test records).
4. Three headline numbers, each with the code used.
5. Questions for the data owner.

### D2. Audit of the draft

| # | Quoted claim | Correct statement | Proof | Error type |
| --- | --- | --- | --- | --- |
| 1 | "The file holds 20,702 orders" | 20,702 is rows; there are 20,432 real orders, after removing 240 duplicates and 30 test records | `raw[raw.customer_id != 'test_01'].order_id.nunique()` gives 20,432 | Rows counted as orders |
| 2 | "Mumbai delivered 3,380 orders" | Mumbai delivered 9,947 orders | `((raw.city == 'Mumbai') & (raw.status == 'delivered')).sum()` gives 3,380: one spelling of three, duplicates included | Uncleaned text values |
| 3 | "Average customer satisfaction is 4.2 out of 5" | Cannot be computed; no satisfaction column exists | `raw.columns` lists 11 columns, none of them a rating | Invented data |
| 4 | "7.7 minutes, so the 10-minute promise is met for almost every order" | The average is right (7.68), but 15.74% of orders are late, about 1 in 6 | `(delivered.delivery_minutes > 10).mean()` gives 0.1574 | Average used to answer a question about a share |
| 5 | "The fastest delivery took 1.0 minute, a new record" | The fastest real delivery took 2.6 minutes; all 30 rows at 1.0 minute are test records | `raw[raw.delivery_minutes == 1.0].customer_id.unique()` gives only test_01 | Test data left in |
| 6 | "86.5% in week 1 to 81.3% in week 4, a 12-point drop" | The two figures are right, but the drop is 5.25 points | `sql/03_by_week.sql`: 86.51 - 81.26 = 5.25 | Arithmetic |
| 7 | "Late deliveries are caused by a shortage of riders" | Cause unknown; the data has no rider column | `raw.columns` | Unsupported cause |
| 8 | "Delays are skyrocketing everywhere, so the worst cluster should be closed" | The fall is in the Evening only (75.81% to 64.91%); other hours held at 92.29% to 92.44%. Whitefield fell 3.30 points, less than the average fall, and nothing here tests what closing it would do | `sql/06_evening_trend.sql` and the week 1 and week 4 cluster table in the run output | Exaggeration and an unsupported action |

### D3. Reusable pipeline

```
RECONCILIATION
raw 20,702 - duplicates 240 - tests 30 = clean 20,432
clean 20,432 = delivered 19,772 + cancelled 660
SUMMARY
Overall compliance: 84.26%
Bengaluru: 84.92%
Mumbai: 83.60%
Worst cluster: Whitefield (74.46%)
```

This matches the A1 reconciliation and the A3 overall and by-city figures.

## Part E: Decision, explainer, extension and quality

### E1. Decision memo

To: Regional operations director

**Decision Required**

Approve three targeted actions, starting with the evening peak, instead of a general speed-up across all 16 stores.

**What We Found**

From 2 to 29 November 2026, 84.26% of delivered orders arrived within 10 minutes, against the 90% target. Compliance fell from 86.51% in week 1 to 81.26% in week 4, a drop of 5.25 points.

Three patterns stand out. Evening (19-21) is the largest: 70.26% on time, while every other day-part is above 90%. Whitefield reaches 74.46%, against 88.31% for the next-lowest Bengaluru cluster. Fruits & Vegetables reaches 74.34% in Mumbai, against 85.99% in Bengaluru.

Ice Cream & Frozen looks weak at 83.07%, but it is not a bottleneck. About half of its orders come in the Evening, and outside the Evening it is no slower than Grocery & Staples.

**Evidence**

| Pattern | Orders | Compliance | Excess late orders | Gap in mean minutes (95% CI) |
| --- | --- | --- | --- | --- |
| Evening (19-21) | 7,387 | 70.26% | 1,034.0 | 2.08 (2.00 to 2.15) vs other day-parts |
| Whitefield | 2,478 | 74.46% | 242.9 | 1.34 (1.23 to 1.45) vs other clusters |
| Mumbai, Fruits & Vegetables | 1,968 | 74.34% | 195.1 | 1.33 (1.20 to 1.45) vs other Mumbai categories |

**Recommendation**

| Action | Owner | Due |
| --- | --- | --- |
| Trial extra picking and dispatch cover from 19:00 to 22:00 in the four stores with the most late evening orders | City operations heads | 18 January 2027 |
| Review Whitefield's delivery area and compare late rates at equal distances | Bengaluru operations head | 25 January 2027 |
| Time the picking and packing of fresh produce in two Mumbai stores and two Bengaluru stores | Mumbai operations head | 25 January 2027 |

**Next Steps**

Compare the trial stores with similar stores after two weeks. Extend the evening cover only if their compliance rises more. Start recording rider and picker numbers per hour, so that causes can be tested.

**Limitations**

The data is synthetic and covers four weeks. It has no rider, staffing or weather columns, so for all three patterns the cause is unknown. The patterns overlap, so their excess late orders cannot be added together.

### E2. Explainer for a dark-store manager

Our promise is delivery within 10 minutes. "84% compliance" means that out of every 100 orders we delivered, about 84 kept that promise and 16 did not. The target is 90.

You may hear that our average delivery takes under 8 minutes, which sounds as if we are doing fine. But an average mixes quick and slow orders. Two orders that take 4 and 12 minutes average 8, and one of those customers still waited too long. The promise is made to each customer, so we count kept promises instead of averaging minutes.

You will also see a "95% interval". Evening orders took about 2.08 minutes longer than orders at other times, with an interval of 2.00 to 2.15. We only have four weeks of orders, so the exact gap could be a little different. The interval gives the range that fits our data well. If the range includes zero, there may be no real difference at all. Here it is well above zero, so slower evenings are not just bad luck.

### E3. Extension X3: the trend

| Week | Evening share of orders | Evening compliance | Other hours | Overall |
| --- | --- | --- | --- | --- |
| 1 | 35.09% | 75.81% | 92.29% | 86.51% |
| 2 | 36.01% | 72.17% | 93.04% | 85.52% |
| 3 | 37.75% | 69.03% | 92.64% | 83.73% |
| 4 | 40.60% | 64.91% | 92.44% | 81.26% |

Both cause the fall, but falling Evening compliance is the larger part. Splitting the 5.25-point drop with average weights, falling Evening compliance explains about 4.1 points and the rising Evening share about 1.2 points. Compliance in other hours barely moved (+0.15 points).

### E4. AI-use log

See `docs/AI_LOG.md`.

### E5. Engineering and documentation quality

Answers are in task order and labelled. The three scripts run in order from a clean checkout. Each SQL file opens with the question it answers. No file holds secrets.

Naming note: the brief lists the cleaning script as both `clean.py` (A1, Submission Guidelines, E5) and `clean_data.py` (repository layout). This repository uses `clean.py`.

## Full output of analysis.py

```
=== sql/01_overall.sql ===
 orders  on_time  compliance_pct
  19772    16659           84.26

=== sql/02_by_city.sql ===
     city  orders  on_time  compliance_pct
Bengaluru    9825     8343           84.92
   Mumbai    9947     8316           83.60

=== sql/03_by_week.sql ===
 week  orders  on_time  compliance_pct
    1    4936     4270           86.51
    2    4960     4242           85.52
    3    4935     4132           83.73
    4    4941     4015           81.26

=== sql/04_by_daypart.sql ===
   day_part  orders  late_orders  compliance_pct
  1 Morning    3509          274           92.19
   2 Midday    3253          240           92.62
3 Afternoon    3739          268           92.83
  4 Evening    7387         2197           70.26
    5 Night    1884          134           92.89

=== sql/05_by_cluster.sql ===
     city      cluster  orders  late_orders  compliance_pct  worst_rank
Bengaluru   Whitefield    2478          633           74.46           1
Bengaluru  Koramangala    2473          289           88.31           2
Bengaluru  Indiranagar    2399          276           88.50           3
Bengaluru   HSR Layout    2475          284           88.53           4
   Mumbai  Lower Parel    2534          420           83.43           1
   Mumbai Andheri West    2466          404           83.62           2
   Mumbai        Powai    2460          402           83.66           3
   Mumbai       Bandra    2487          405           83.72           4

=== sql/06_evening_trend.sql ===
 week  orders  evening_share_pct  evening_compliance_pct  other_compliance_pct  compliance_pct
    1    4936              35.09                   75.81                 92.29           86.51
    2    4960              36.01                   72.17                 93.04           85.52
    3    4935              37.75                   69.03                 92.64           83.73
    4    4941              40.60                   64.91                 92.44           81.26

=== A2 <= 10 versus < 10 ===
 rule  compliance_pct  on_time
<= 10           84.26    16659
 < 10           83.38    16486
Orders at exactly 10.0 minutes: 173

=== A3 pandas agrees with SQL ===
overall 84.26  Bengaluru 84.92  Mumbai 83.6

=== B3 by category ===
                 category  orders  late_orders  compliance_pct  excess_late
      Fruits & Vegetables    3874          772           80.07        162.1
       Ice Cream & Frozen    2387          404           83.07         28.2
Personal Care & Household    1877          285           84.82        -10.5
        Grocery & Staples    5429          784           85.56        -70.8
           Dairy & Bakery    2912          409           85.95        -49.5
       Snacks & Beverages    3293          459           86.06        -59.5

=== B3 category x city ===
                 category  Bengaluru  Mumbai
           Dairy & Bakery      84.49   87.41
      Fruits & Vegetables      85.99   74.34
        Grocery & Staples      85.06   86.06
       Ice Cream & Frozen      81.89   84.23
Personal Care & Household      84.94   84.69
       Snacks & Beverages      85.96   86.17

=== B3 category x evening ===
                 category  Evening  Other hours
           Dairy & Bakery    73.25        93.49
      Fruits & Vegetables    61.35        88.77
        Grocery & Staples    71.68        93.58
       Ice Cream & Frozen    72.34        93.67
Personal Care & Household    70.56        93.49
       Snacks & Beverages    72.10        93.96

=== B3 evening share of orders by category (%) ===
                 category  evening_pct
           Dairy & Bakery         37.2
      Fruits & Vegetables         31.7
        Grocery & Staples         36.6
       Ice Cream & Frozen         49.7
Personal Care & Household         37.8
       Snacks & Beverages         36.1

=== B4 day_part ===
 day_part  orders  late_orders  compliance_pct  excess_late
  Evening    7387         2197           70.26       1034.0
    Night    1884          134           92.89       -162.6
   Midday    3253          240           92.62       -272.2
  Morning    3509          274           92.19       -278.5
Afternoon    3739          268           92.83       -320.7

=== B4 cluster ===
     cluster  orders  late_orders  compliance_pct  excess_late
  Whitefield    2478          633           74.46        242.9
 Lower Parel    2534          420           83.43         21.0
Andheri West    2466          404           83.62         15.7
       Powai    2460          402           83.66         14.7
      Bandra    2487          405           83.72         13.4
 Koramangala    2473          289           88.31       -100.4
 Indiranagar    2399          276           88.50       -101.7
  HSR Layout    2475          284           88.53       -105.7

=== B4 city_category ===
                        city_category  orders  late_orders  compliance_pct  excess_late
         Mumbai | Fruits & Vegetables    1968          505           74.34        195.1
       Bengaluru | Ice Cream & Frozen    1176          213           81.89         27.8
          Mumbai | Ice Cream & Frozen    1211          191           84.23          0.3
           Bengaluru | Dairy & Bakery    1451          225           84.49         -3.5
   Mumbai | Personal Care & Household     934          143           84.69         -4.1
Bengaluru | Personal Care & Household     943          142           84.94         -6.5
        Bengaluru | Grocery & Staples    2704          404           85.06        -21.7
       Bengaluru | Snacks & Beverages    1645          231           85.96        -28.0
          Mumbai | Snacks & Beverages    1648          228           86.17        -31.5
      Bengaluru | Fruits & Vegetables    1906          267           85.99        -33.1
              Mumbai | Dairy & Bakery    1461          184           87.41        -46.0
           Mumbai | Grocery & Staples    2725          380           86.06        -49.0

=== B4 mean distance (km) by cluster ===
     cluster  distance_km
Andheri West         0.92
      Bandra         0.91
  HSR Layout         0.92
 Indiranagar         0.92
 Koramangala         0.92
 Lower Parel         0.92
       Powai         0.93
  Whitefield         1.65

=== B4 mean distance (km), Whitefield versus the rest ===
 is_whitefield  distance_km
         False         0.92
          True         1.65

=== B5 confidence intervals (minutes) ===
                           comparison  n_segment  n_comparison   gap  ci_low  ci_high  includes_zero
           Evening vs other day-parts       7387         12385  2.08    2.00     2.15          False
         Whitefield vs other clusters       2478         17294  1.34    1.23     1.45          False
Mumbai F&V vs other Mumbai categories       1968          7979  1.33    1.20     1.45          False
      Ice Cream vs Grocery, all hours       2387          5429  0.23    0.10     0.36          False
Ice Cream vs Grocery, outside Evening       1201          3441 -0.11   -0.25     0.02           True

=== D2 evidence ===
unique real orders: 20,432
rows spelled exactly 'Mumbai' and delivered (raw): 3,380
same, after removing duplicates: 3,343
Mumbai delivered after cleaning: 9,947
columns: order_id, customer_id, store_id, city, order_ts, category, items, order_value_inr, distance_km, delivery_minutes, status
mean minutes 7.68, median 7.3, late 15.74%
raw rows at 1.0 minute that are test records: 30
raw rows at 1.0 minute from real customers: 0
fastest real delivery: 2.6

=== D2 cluster compliance week 1 and week 4 ===
     cluster     1     4
Andheri West 87.73 80.54
      Bandra 85.01 79.68
  HSR Layout 91.71 84.01
 Indiranagar 89.30 85.84
 Koramangala 90.50 84.35
 Lower Parel 86.52 81.65
       Powai 85.49 80.80
  Whitefield 76.50 73.20
```
