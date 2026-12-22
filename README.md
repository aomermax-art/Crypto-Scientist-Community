# Crypto Scientist — Community Edition

A synthetic-only, MIT-licensed Python contributor workspace for Crypto Scientist, a research prototype that aims to investigate reproducible financial time-series methods, data quality, and fault-tolerant scientific automation. The private working installation and its protected evaluation data are intentionally **not** included.

## Run the examples
Python 3.11+; standard library only. No account, keys, network, paid service, or real market data.

```sh
python -m unittest discover -s tests -v
python demo.py
```

This demonstration tests hourly experiment scheduling, atomic checkpoints, resume, and duplicate prevention. It does not predict prices, trade, or establish profitability. The project has not demonstrated an independent trading edge.

## Help wanted
- Python/testing: strengthen concurrent reservation tests and crash recovery.
- Scientific methodology: design synthetic negative controls for time-series leakage, drift, dependence, and multiplicity.
- Data engineering: propose quality checks that reject missing timestamps without fabrication.
- Software operations: improve documentation and demonstrate local scheduler reliability without extra permissions or costs.

Please open an issue first with a reproducible example or a small suggested change. Keep contributions local, synthetic, and **PAPER ONLY**. No API keys, personal/private files, market data, protected evaluations, live trading, paid services, or weakening of safety controls.

See CONTRIBUTING.md. License: MIT. Volunteer participation is optional; no investment, fees, or funding is requested.