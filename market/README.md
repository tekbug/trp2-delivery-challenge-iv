# The simulated market

The simulated prospects and the owner's script live where the code that runs them lives:

- `twin/world.py`: the mock world, with the prospects, the owner's people and their hidden rules, the policy pages and the slow, untidy
  answers the real world gave (timeouts, 503s, events sent twice).
- `twin/script.py`: the owner's script and the scripted readers, including the owner's mid-week price change.
- `twin/market_week.py`: the market week played end to end on the mock, with its checks; results in `experiments/E013-market-week/`.
- `interim/world/`: the interim Sim Hours world the mock was built from.

The mock holds no graded client's words: it was changed only in shape after each real run, mock first, then the fix.
