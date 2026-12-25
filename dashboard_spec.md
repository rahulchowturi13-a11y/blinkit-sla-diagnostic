# Dashboard specification: SLA compliance, Mumbai and Bengaluru

All figures come from `analysis.py` and the files in `sql/`. Delivered orders only, 2 to 29 November 2026. Target: 90%.

## C1. Five worksheets

| # | Question answered | Chart type | Columns shelf | Rows shelf | Marks (colour) | Filters | Values the view shows |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Are we keeping the promise? | Big number | none | none | Text: compliance; green at or above 90%, red below | City | 84.26% against 90%, 5.74 points short |
| 2 | Is it getting worse? | Line with a 90% reference line | Week | Compliance | One dark line | City | W1 86.51%, W2 85.52%, W3 83.73%, W4 81.26% |
| 3 | When do we miss? | Vertical bars with a 90% reference line | Day-part, in time order | Compliance | Green at or above 90%, red below | City | Morning 92.19%, Midday 92.62%, Afternoon 92.83%, Evening 70.26%, Night 92.89% |
| 4 | Where do we miss? | Horizontal bars, sorted by excess late orders | Compliance | Cluster | Green at or above 90%, red below | City, Top N | Whitefield 74.46%, Lower Parel 83.43%, Andheri West 83.62%, Powai 83.66%, Bandra 83.72%, Koramangala 88.31%, Indiranagar 88.50%, HSR Layout 88.53% |
| 5 | What do we miss on? | Horizontal bars, lowest first | Compliance | Category | One neutral colour | City | Fruits & Vegetables 80.07%, Ice Cream & Frozen 83.07%, Personal Care & Household 84.82%, Grocery & Staples 85.56%, Dairy & Bakery 85.95%, Snacks & Beverages 86.06% |

All 8 clusters are below 90%, so worksheet 4 is red throughout. The sort order and labels, not the colour, show that Whitefield is the outlier.

## C2. Interactivity

- **City filter:** single-value list (All, Mumbai, Bengaluru), applied to all worksheets.
- **Top-N parameter:** integer, current value 5, range 3 to 8, step 1. It limits worksheet 4 to the top N clusters by excess late orders. At 5 it shows Whitefield (242.9), Lower Parel (21.0), Andheri West (15.7), Powai (14.7) and Bandra (13.4).

| Annotation | Placed on | Exact text | Value |
| --- | --- | --- | --- |
| Mark | Whitefield bar, worksheet 4 | "Whitefield: 74.46%, 242.9 more late orders than the average rate would give" | 74.46%, 242.9 |
| Point | Week 4, worksheet 2 | "Week 4: 81.26%, down 5.25 points from week 1" | 81.26%, 5.25 |
| Area | Evening band, worksheet 3 | "Evening 19-21: 70.26%, 2,197 of 3,113 late orders" | 70.26%, 2,197 |

The annotations describe All cities, so they should be hidden when one city is selected.

## C3. Layout and refresh

Canvas: 1200 x 768.

| Order | Component | Position | Size |
| --- | --- | --- | --- |
| 1 | Title, City filter, Top-N parameter | Top, full width | 1200 x 68 |
| 2 | Worksheet 1, big number | Upper left | 300 x 300 |
| 3 | Worksheet 2, trend by week | Upper right | 900 x 300 |
| 4 | Worksheet 3, day-part | Lower left | 400 x 400 |
| 5 | Worksheet 4, cluster | Lower middle | 400 x 400 |
| 6 | Worksheet 5, category | Lower right | 400 x 400 |

The order follows the reader's questions: how are we doing, is it changing, then when, where and on what.

**Refresh:** once a day, before the morning review. Staffing and stock decisions are made daily or weekly, so a real-time feed would add running cost without changing any decision.
