# water-ledger

[![tests](https://github.com/philipp-gandolfi/water-ledger/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/water-ledger/actions/workflows/tests.yml)

**A farm that applies less water has not necessarily saved any for the basin. water-ledger splits a season's applied water into what the crop consumed and what returned, using evapotranspiration from OpenET, and checks whether a savings claim changes what leaves the basin.**

Independent open-source project. Not affiliated with or endorsed by OpenET, its partners or any water agency. Not hydrological or legal advice.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/water-ledger?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `water-ledger demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/water-ledger
cd water-ledger
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
water-ledger demo
```

## What you will see

```text
MODEL data: an invented almond block before and after switching to drip.
Field     Season    Applied  Consumed  From applied  Not consumed
Block 7   2025        320.0     293.3         263.3          56.7
Block 7   2026        280.0     300.0         270.0          10.0
Acre-feet. Consumed = actual evapotranspiration over the field's acres.
- Applied water changed by -40.0 acre-feet; consumed water by +6.7.
- No consumptive savings: the field still evaporates as much. The cut came from water that used to return to the basin, so downstream users or the aquifer may lose it.
```

## The problem

Irrigation withdrawals include water that later returns to streams or recharges groundwater, as well as water consumed through evaporation and transpiration. In a basin with falling groundwater, only less consumption keeps water in the basin. A claim of savings should say which one it means.

## What it does

For each field and season you enter acres, applied water (acre-feet), actual evapotranspiration (inches, for example summed from OpenET's monthly values), precipitation and the share of it the crop can use. The ledger reports:

- **consumed:** evapotranspiration over the field
- **consumed from applied water:** consumption beyond effective precipitation, capped at what was applied
- **not consumed:** applied water the crop did not use; it percolated, ran off or stayed in storage, and the ledger cannot tell which

`savings_claim(before, after)` compares two seasons and says whether the cut in applied water is also a cut in consumption, and flags a change in acreage.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

A field-level ledger with one season at a time: no soil-moisture carry-over, no deep percolation timing, no salinity leaching requirement. The effective-precipitation share is an input you have to justify. The demo block is invented. Nothing here claims an effect under the Sustainable Groundwater Management Act: water that is not consumed is not automatically recharge.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/water-ledger`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
