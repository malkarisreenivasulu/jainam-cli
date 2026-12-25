# Command reference

Global flags appear **before** the subcommand, matching the generated parser below. Examples use `--json holdings`, not `holdings --json`.

| Command | Purpose | Network |
| --- | --- | --- |
| no command / tui | Six-workspace terminal interface | Only on explicit action |
| doctor | Environment variable presence, no token validity claim | No |
| capabilities | Implemented features and gaps | No |
| profile / funds | Account snapshots | Broker reads |
| holdings / positions | Portfolio snapshots | Broker reads |
| orders / trades | Books; no execution | Broker reads |
| search TEXT | Local contract-master search | Local file; no account session needed |
| quote / depth | Demo examples only | Unavailable against ProTrade in this release |
| candles | Historical broker candles | Broker read, sometimes HTTP POST |
| order-preview | Decimal LIMIT ticket estimate | No |

All demo commands use synthetic fixtures and skip the adapter entirely. Demo market identifiers and date arguments are illustrative; they do not validate real contracts. Empty trade books and unmatched searches are valid empty results.

## Scriptable output

JSON is the stable format. Success envelopes for data operations contain `schema_version`, `project`, `operation`, `source`, `received_at`, `freshness`, `request`, `data` and `warnings`. `data` preserves broker payload/envelope shapes; it is not a cross-broker normalized portfolio schema. Diagnostic, capabilities and preview commands have their own documented local objects.

CSV contains `_source`, `_received_at` and `_freshness` columns with the data. Nested dictionaries/lists remain JSON strings in cells. For nested real broker envelopes, use JSON plus a broker-specific `jq` expression to select the desired rows first. Text tables are for people, not parsers. They unwrap broker result records and show at most 50 rows and eight columns for wide tables; a caption identifies truncation. JSON retains the complete broker payload.

## Exit codes

| Code | Meaning |
| ---: | --- |
| 0 | Success; demo doctor also succeeds without credentials |
| 2 | Usage, unsupported feature, invalid local input or file |
| 3 | Missing broker configuration, rejected session or API-level error |
| 4 | Network/timeout, rate limit, HTTP failure or malformed broker response |
| 130 | Interrupted with Ctrl+C |

Data goes to stdout; runtime errors go to stderr. `--json` runtime errors are JSON objects with `error` and `exit_code`. Argument-parser usage errors use argparse's plain stderr output and exit code 2. Terminal startup requires an interactive stdin and stdout.

## Enter an existing session privately

From this repository, run `python scripts/session.py --help`. The [configuration guide](CONFIGURATION.md) explains scoped entry and the `--` separator. The helper imports an existing session for one process; it does not generate or cache credentials.

## Common examples

```bash
jainam-cli --demo --json holdings
jainam-cli --demo --format csv positions > demo-positions.csv
jainam-cli --demo search DEMO
jainam-cli --demo --json holdings | jq -r '.data[] | [.symbol, .quantity, .last_price] | @tsv'
jainam-cli order-preview --instrument DEMO-EQUITY --quantity 10 --price 105.25 --lot-size 1
```

The `jq` example deliberately uses the demo schema. A real broker response may require `.data.result[]` or another source-specific path.

```bash
jainam-cli search RELIANCE
jainam-cli --json candles --exchange NSE --instrument 2885 --start 1767240000000 --end 1767263400000 --interval 1
```

Jainam history uses epoch milliseconds and a broker resolution value. Verify the identifier against your current contract master. Quote and depth return an explicit unsupported-feature error outside demo mode.

## Generated help

The following text comes directly from the installed command parser. Regenerate with `python scripts/generate_reference.py`.

<!-- GENERATED -->

```text
usage: jainam-cli [-h] [--version] [--demo] [--format {table,json,csv}] [--json]
                  {doctor,capabilities,tui,profile,funds,holdings,positions,orders,trades,search,quote,depth,candles,order-preview}
                  ...

Read-only Jainam ProTrade Open API v2 terminal workspace and scriptable CLI.

positional arguments:
  {doctor,capabilities,tui,profile,funds,holdings,positions,orders,trades,search,quote,depth,candles,order-preview}
    doctor              Inspect required environment variables without reading a
                        broker account
    capabilities        Show implemented commands and explicit feature gaps
    tui                 Open the interactive terminal workspace
    profile             Read profile from the broker (or demo fixtures)
    funds               Read funds from the broker (or demo fixtures)
    holdings            Read holdings from the broker (or demo fixtures)
    positions           Read positions from the broker (or demo fixtures)
    orders              Read orders from the broker (or demo fixtures)
    trades              Read trades from the broker (or demo fixtures)
    search              Search an explicitly supplied local contract JSON file
    quote               Read quote; availability depends on the broker API
    depth               Read depth; availability depends on the broker API
    candles             Read candles; availability depends on the broker API
    order-preview       Calculate a local LIMIT ticket estimate; never sends an order

options:
  -h, --help            show this help message and exit
  --version             show program's version number and exit
  --demo                Use clearly marked synthetic data; never contacts a broker
  --format {table,json,csv}
                        Output format; JSON is the stable scripting contract
  --json                Alias for --format json

Run without a subcommand to open the terminal workspace. Use --demo to explore
offline. Live order submission is unavailable.
```

```text
usage: jainam-cli doctor [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli capabilities [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli tui [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli profile [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli funds [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli holdings [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli positions [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli orders [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli trades [-h]

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli search [-h] query

positional arguments:
  query

options:
  -h, --help  show this help message and exit
```

```text
usage: jainam-cli quote [-h] --exchange EXCHANGE --instrument INSTRUMENT

options:
  -h, --help            show this help message and exit
  --exchange EXCHANGE   Broker exchange name, for example NSE or NFO
  --instrument INSTRUMENT
                        Verified broker instrument identifier; no symbol guessing
```

```text
usage: jainam-cli depth [-h] --exchange EXCHANGE --instrument INSTRUMENT

options:
  -h, --help            show this help message and exit
  --exchange EXCHANGE   Broker exchange name, for example NSE or NFO
  --instrument INSTRUMENT
                        Verified broker instrument identifier; no symbol guessing
```

```text
usage: jainam-cli candles [-h] --exchange EXCHANGE --instrument INSTRUMENT --start
                          START --end END [--interval INTERVAL]

options:
  -h, --help            show this help message and exit
  --exchange EXCHANGE   Broker exchange name, for example NSE or NFO
  --instrument INSTRUMENT
                        Verified broker instrument identifier; no symbol guessing
  --start START         Start time as epoch milliseconds
  --end END
  --interval INTERVAL   Broker-supported resolution value; default: 60
```

```text
usage: jainam-cli order-preview [-h] --instrument INSTRUMENT --quantity QUANTITY
                                --price PRICE [--side {BUY,SELL}]
                                [--lot-size LOT_SIZE]

options:
  -h, --help            show this help message and exit
  --instrument INSTRUMENT
  --quantity QUANTITY
  --price PRICE
  --side {BUY,SELL}
  --lot-size LOT_SIZE
```
