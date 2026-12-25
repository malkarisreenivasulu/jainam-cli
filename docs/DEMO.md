# Five-minute demonstration

This script adapts the supplied Kite demonstration transcript into a reproducible walkthrough of this release. Keep demo mode visible in every capture. It makes no production or performance claim.

## 0:00 · Launch

```bash
jainam-cli --demo
```

Say: “This is Jainam CLI. It offers an interactive terminal workspace and individual shell commands. Everything in this demonstration is synthetic and works offline.”

## 0:30 · Account overview

Choose **Profile**, then **Funds**. Explain that each button requests one snapshot and replaces the result panel. Point out the permanent demo status band. These balances are invented.

## 1:10 · Instrument discovery

Press **2**, type `DEMO`, then choose **Search**. Explain exchange and instrument identifiers. Real Jainam searches use an explicitly supplied local contract file. A matching symbol is not enough to identify an option expiry or lot size.

## 1:50 · Portfolio

Leave the input and select **3**. Choose **Holdings** and then **Positions**. Explain snapshot values, quantity, average cost and the difference between realized and unrealized P&L. This release reports source data and does not calculate a reconciled portfolio return.

## 2:30 · Orders and diagnostics

Select **4**, then **Order book**. The sample is cancelled; no order was sent. Select **5** and run the configuration check. Empty credentials are expected in demo mode. The tool checks local presence and does not claim that a broker session is valid.

## 3:10 · Shell workflows

Quit the workspace and run:

```bash
jainam-cli --demo --json holdings
jainam-cli --demo --format csv positions
jainam-cli --demo --json holdings | jq -r '.data[] | [.symbol, .quantity] | @tsv'
```

Explain the envelope's source, received time and freshness fields. In broker mode, retrieval time does not prove exchange freshness. The `jq` expression is specific to demo fields.

## 4:10 · Local ticket preview

```bash
jainam-cli order-preview --instrument DEMO-EQUITY --quantity 10 --price 105.25
```

Explain exact decimal gross value and `submitted: false`. The preview does not validate tick size, margin, contract status or liquidity. It is not an executable order payload and cannot place an order.

## 4:45 · Next steps

Show the [screen guide](SCREENS.md), [configuration](CONFIGURATION.md) and [feature comparison](RESEARCH.md). Explain that streams, charts, option chains, live trading and investment-product features need additional implementation. This is an initial broker CLI release, not a drop-in replacement for all Kite functionality.
