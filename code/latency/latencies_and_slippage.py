#!/usr/bin/env python3
"""
Crypto Engineering Notes – Latency

Per-order latency calculations and a simple top-of-book slippage estimator.

© Dr. Yves J. Hilpisch | The Python Quants GmbH
Research, structuring, drafting, and visualizations were assisted by different
LLMs as co-writing tools under human direction.
"""

import pandas as pd  # type: ignore[import-not-found]


def load_events(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["ts"] = pd.to_datetime(df["ts_ns"], unit="ns", utc=True)
    return df


def order_latencies(events: pd.DataFrame) -> pd.DataFrame:
    sent = events[events["event"] == "sent"].set_index("order_id")
    ack = events[events["event"] == "ack"].set_index("order_id")
    joined = sent[["venue_id", "ts"]].join(
        ack[["ts"]],
        how="inner",
        lsuffix="_sent",
        rsuffix="_ack",
    )
    joined["latency_ms"] = (
        joined["ts_ack"] - joined["ts_sent"]
    ).dt.total_seconds() * 1000
    return joined.reset_index()


def join_with_tob(latencies: pd.DataFrame, tob: pd.DataFrame) -> pd.DataFrame:
    # Quote updates rarely share exact timestamps with order events, so
    # exact-timestamp joins leave almost every row empty. merge_asof instead
    # attaches the most recent quote at or before each send and ack time.
    quotes = tob.sort_values("ts")
    l = latencies.sort_values("ts_sent")
    l = pd.merge_asof(
        l,
        quotes[["ts", "mid"]].rename(columns={"mid": "mid_at_send"}),
        left_on="ts_sent",
        right_on="ts",
    )
    l = l.drop(columns="ts").sort_values("ts_ack")
    l = pd.merge_asof(
        l,
        quotes[["ts", "best_bid", "best_ask"]].rename(
            columns={"best_bid": "best_bid_ack", "best_ask": "best_ask_ack"}
        ),
        left_on="ts_ack",
        right_on="ts",
    )
    return l.drop(columns="ts")


def estimate_slippage(lat_tob: pd.DataFrame, side: str) -> pd.Series:
    if side == "buy":
        exec_price = lat_tob["best_ask_ack"]
    else:
        exec_price = lat_tob["best_bid_ack"]
    ref = lat_tob["mid_at_send"]
    return (exec_price - ref) / ref * 10_000  # basis points


def main() -> None:
    events = load_events("client_events.csv")
    lat = order_latencies(events)
    print(lat[["order_id", "venue_id", "latency_ms"]].head())


if __name__ == "__main__":
    main()

