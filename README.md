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

## Research roadmap update — 30 December 2026

The research direction now includes competing causal explanations, evidence selection, uncertainty calibration, failure-aware memory and independently checked experimental handoffs. These ideas remain research candidates: this community demonstration has not independently established market prediction, scientific autonomy or profitability. The community repository remains synthetic-only.

### New volunteer review priorities
- Propose small synthetic counterexamples for causal confusion, confounding and missing information.
- Suggest tests for calibration, stale memory, duplicate experiments and safe abstention.
- Review fault recovery and the separation between research decisions and independent evaluation.

Please submit a reproducible synthetic example, no live data or credentials. No paid services or real orders. Do not weaken safety checks or claim success without independent results.
