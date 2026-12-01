# Examples

The running example of the presentation (Gianola, Montali, Winkler: *Object-Centric
Conformance Alignments with Synchronization*, CAiSE 2024) and a counterexample to the paper's
optimality theorem. Each log is also a default log of Ocelescope.

| # | File | What it is | Default log |
| --- | --- | --- | --- |
| 1 | [`running-example.jsonocel`](running-example.jsonocel) | The running example: `pick item` relates only to its product (Example 1) | **Running example** |
| 2 | [`running-example-pick-item-with-order.jsonocel`](running-example-pick-item-with-order.jsonocel) | The same log, `pick item` also relates to the order (as in Example 2 and Fig. 4) | **Running example, pick item with order** |
| 3 | [`running-example-opid.ocelescope`](running-example-opid.ocelescope) (or [`.pnml`](running-example-opid.pnml)) | The OPID of Fig. 3, for both running example logs | |
| 4 | [`counterexample.jsonocel`](counterexample.jsonocel) | A log for which oCoCoMoT misses the optimal alignment | **Counterexample to Theorem 1** |
| 5 | [`counterexample-opid.ocelescope`](counterexample-opid.ocelescope) (or [`.pnml`](counterexample-opid.pnml)) | Its OPID | |
| 6 | [`counterexample-ocpn.ocelescope`](counterexample-ocpn.ocelescope) | The same net as a plain object-centric Petri net (an Ocelescope `PetriNet` resource) | |

Logs are OCEL 2.0 JSON. The OPIDs come twice: as OPID resources (`.ocelescope`) and in
oCoCoMoT's PNML, the source the resources are made from. In Ocelescope: import the default log,
upload the OPID's `.ocelescope` (Upload; it appears among the OPIDs, no saving needed), then
**OPID Conformance → Alignments**, ▶ Align. The plain net (6) is uploaded the same way and aligned
in **Object-Centric Alignments**. `tests/test_runs.py` checks that each `.ocelescope` OPID equals
its PNML and aligns the same.
`data/event_logs/*.db` are built from the logs by `uv run python scripts/build-example-logs.py`.

## The running example (1–3)

| Event | Objects (1) | Objects (2) | Activity | Time |
| --- | --- | --- | --- | --- |
| e1 | o1, p1 | o1, p1 | place order | 09:01 |
| e2 | o1 | o1 | payment | 09:02 |
| e3 | p1 | **o1**, p1 | pick item | 09:03 |
| e4 | o2, p2 | o2, p2 | place order | 09:04 |
| e5 | p2 | **o2**, p2 | pick item | 09:05 |
| e6 | o2 | o2 | payment | 09:06 |
| e7 | o1, p2 | o1, p2 | ship | 09:07 |
| e8 | o2, p1 | o2, p1 | ship | 09:08 |

o1, o2 are orders, p1, p2 products; the products are shipped with the wrong orders.

The OPID (3) keeps every product with its order after `place order`: tokens (o, p). Its
`pick item` takes such a token, so it binds the order *and* the product, and a synchronous move
needs the event to name both.

| | Log 1 (`pick item` → product) | Log 2 (`pick item` → order, product) |
| --- | --- | --- |
| The OPID of Fig. 3 (3) | **13** (oCoCoMoT reports 11): neither `pick item` can be synchronous | **8**, as in Fig. 4: the two `ship` events are log moves (2 + 2), the right shipments model moves (2 + 2) |
| The object-centric Petri net of Fig. 1(a) | **0**: it does not track which product belongs to which order | |

oCoCoMoT reports less than the alignment it returns costs: its edit distance miscounts log moves
before the first model step (`logcostup2` in `objectcentric/encoding.py` uses `trace[j]` where it
means `trace[k]`). The module shows the alignment's cost with a warning.

## The counterexample (4, 5)

oCoCoMoT returns cost **2** for this log, although a perfect alignment (cost **0**) exists in the
sense of Def. 10, read as the proof of the optimality theorem builds alignments (extended
version, Appendix B, Def. 14).

### The reading of Def. 10

An alignment is a graph of moves with two kinds of edges:

- **Log edges** connect moves whose events are linked in the trace graph T_X. The log projection
  uses only these, and it must be isomorphic to T_X.
- **Model edges** connect moves whose firings are consecutive in the run ρ. The model projection
  uses only these, and it is the chain of ρ.

Together the two kinds of edges must be acyclic. Equivalently, an alignment interleaves moves
whose log side is *some* topological order of T_X and whose model side is ρ. The encoding only
considers the timestamp order of the events (Section 5: e₁, …, e_m with πtime(e₁) ≤ … ≤
πtime(e_m)); alignments that need two unrelated events in the other order are never compared.

### The OPID (5)

```text
new order ──place order──▶ placed ─┐                    ┌─▶ assigned order ───────────────────┐
                                   ├──assign (silent)──┤                                     ├──ship──▶ shipped, delivered
new product ───────────────────────┘                    └─▶ assigned product ──pick item──▶ picked ─┘
```

The silent `assign` takes the placed order and a product, so in every run `place order` fires
before `pick item`, although the two share no object. Every place holds objects of one type and
every arc carries one variable: there are no tuple tokens, and the net is a plain object-centric
Petri net written as an OPID (Remark 1). The effect is not about identity synchronization.

### The log (4)

| Event | Objects | Activity | Time |
| --- | --- | --- | --- |
| e1 | p1 | pick item | 09:01 |
| e2 | o1 | place order | 09:02 |
| e3 | o1, p1 | ship | 09:03 |

The trace graph orders only the events of each object (`pick item → ship` for p1, `place order →
ship` for o1); `pick item` and `place order` share no object and stay unordered.

### The perfect alignment: cost 0

| | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| log | ≫ | ≫ | place order | ≫ | pick item | ship |
| model | τ create order | τ create product | place order | τ assign | pick item | ship |

The log side `place order, pick item, ship` is a topological order of T_X, the model side is ρ:
the graph is acyclic, every event is a synchronous move, silent firings cost nothing.

### The same net as an object-centric Petri net (6): cost 0

`counterexample-ocpn.ocelescope` is the OPID (5) without identifiers: one object type per place,
one object per arc, initial places `new order` and `new product` instead of the ν transitions,
final places `shipped` and `delivered`. Aligned as Liss et al. align (the OC Alignments module),
the log (4) has **0 deviations**: `place order` and `pick item` share no object, so the alignment
syncs them in the order the net needs:

| Move | sync | τ | sync | sync |
| --- | --- | --- | --- | --- |
| log | place order (o1) | ≫ | pick item (p1) | ship (o1, p1) |
| model | place order | assign (o1, p1) | pick item | ship |

The only cost is ε for the silent `assign`. The two nets accept the same runs for this log, so
the difference to oCoCoMoT's 2 comes from the timestamp order, not from synchronization.

### What oCoCoMoT returns: cost 2

The encoding aligns the events in timestamp order: `pick item, place order, ship`. No run fires
`pick item` first (it needs the token `assign` produces, and `assign` needs `place order`), so one
of the two events becomes a log move and a model move (1 + 1). With `place order` logged first,
oCoCoMoT returns 0.

`tests/test_runs.py` and `tests/test_petri_nets.py` pin all these results.
