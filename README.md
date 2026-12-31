# Airline Operations Analytics

A five-page Power BI report on punctuality, delays, route performance and ground efficiency across **1,048,575 US flight records** from January 2019 to August 2023.

**Tools:** Power BI · DAX · Python (pandas, Matplotlib)

![On-time performance by airline](outputs/figures/on_time_by_airline.png)

## Business problem

A single punctuality percentage does not show an airline or airport manager where delays build up or what to look at first. This project uses flight-level data to answer four questions:

- How reliable is the network, and how has that changed over time?
- Which airlines, airports and routes carry the largest delay burden?
- What are the main recorded causes of delay?
- Where do taxi times and schedule accuracy leave room for improvement?

## Key results

| Metric | Value |
|---|---:|
| On-time performance (arriving less than 15 minutes late) | 81.61% |
| Average arrival delay | 4.26 min |
| Average departure delay | 10.05 min |
| Cancellation rate | 2.63% |
| Diversion rate | 0.23% |
| Average taxi-out / taxi-in time | 16.64 / 7.68 min |

- **Airlines differ widely.** Endeavor Air leads at 87.0% on time. Frontier and JetBlue are lowest at 73.0%.
- **Two causes dominate.** Late aircraft (37.8%) and carrier issues (36.5%) make up about three quarters of attributed delay minutes.
- **Delay is concentrated.** Five destination airports (DFW, ORD, DEN, ATL and CLT) account for 21.5% of all positive arrival-delay minutes.
- **Delays build through the day.** Flights scheduled between 05:00 and 09:59 arrive early on average, while those scheduled from 19:00 to 21:59 arrive more than 10 minutes late.
- **One route stands out.** Chicago to New York is both the busiest route (2,398 flights) and the one with the most net arrival-delay minutes (26,428).

| Recorded causes | Time of day |
|---|---|
| ![Share of delay minutes by cause](outputs/figures/delay_causes.png) | ![Arrival delay by departure hour](outputs/figures/delay_by_departure_hour.png) |

![Monthly on-time performance](outputs/figures/monthly_on_time.png)

## Dashboard pages

| Page | Focus |
|---|---|
| Executive Overview | Flight volume, on-time performance, average delay and cancellations |
| Flight Delay Analysis 1 | Delay by state and airport, with early and late departure rates |
| Flight Delay Analysis 2 | Delay severity, causes, and patterns by month, weekday and hour |
| Airline & Route Performance | Airline punctuality ranking, delay-cause mix, busiest and most delayed routes |
| Operational Efficiency | Taxi times, take-off and landing activity, schedule variance and disruption trends |

Slicers cover fields such as year, airline and city. A what-if parameter controls the Top N selection on some visuals.

## Recommendations

1. Start operational reviews at the five airports with the largest delay burden.
2. Review aircraft rotations and turnaround buffers, since late aircraft is the largest recorded cause.
3. Track total delay minutes and average delay together, so that high traffic is not mistaken for poor performance.
4. Investigate Chicago–New York and the Florida–New York routes for slot timing and schedule padding.

## Repository structure

```text
├── dashboard/airline_operations_dashboard.pbix   Power BI report
├── data/airline_flights.parquet                  Flight-level dataset (32 columns)
├── dax/
│   ├── core_measures.dax                         Measures from the report's DAX query
│   └── supporting_measures.dax                   Further measures and calculated columns
├── docs/project_report.pdf                       Full project report
├── outputs/                                      KPI summary and charts
├── scripts/build_summary.py                      Rebuilds everything in outputs/
└── requirements.txt
```

## Getting started

**Explore the dashboard:** download [`airline_operations_dashboard.pbix`](dashboard/airline_operations_dashboard.pbix) and open it in Power BI Desktop. The data is already loaded in the file. Refreshing it requires the original Excel source files, which are not included.

**Reproduce the figures** (Python 3.10 or later):

```bash
pip install -r requirements.txt
python scripts/build_summary.py
```

## Data model and definitions

`Airline` is the flight-level fact table, with one row per flight. `Airport Lookup` adds state details for destination airports, and `Input Range` is a disconnected table that drives the Top N control.

- **On time:** a completed flight with an arrival delay below 15 minutes.
- **Completed:** neither cancelled nor diverted.
- **Negative delay:** an early departure or arrival, kept as a valid value.

## Limitations

- The dataset stops at Excel's worksheet row limit, so it is a subset of a larger source. Results describe this extract, not all US flights.
- Delay causes are recorded for only about 18% of flights. Blank causes are treated as unknown, not zero.
- About 8% of destination airport codes have no match in the airport lookup, which affects the state-level visuals.
- The analysis is descriptive and does not establish cause and effect.

## Project team

Tejas Mahajan, Yash Jajoo, Bhuvana Dantuluri, Supriya P and Swarangi Gulalkari.

Completed as a group project for a Visual Analytics course.
