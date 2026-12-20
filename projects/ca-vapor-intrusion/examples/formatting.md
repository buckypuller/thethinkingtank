---
title: Which building gets the most weight?
subtitle: A worked example with synthetic vapor intrusion data
study: ca-vapor-intrusion
version: "0.1"
date: 2026-12-18
status: draft
type: paper
author: The Thinking Tank (AI-generated example)
bibliography: sources.bib
---

The same three pairs of concentrations give two answers, **2.0%** and **3.4%**. What changes when we divide first and average second?

The [study brief](../brief.md) calls for an audit of California’s vapor intrusion guidance [@ca2023]. We invented all three buildings and their measurements to illustrate the arithmetic. This example makes no finding about the guidance.

## One ratio per building

For each building $i$, divide the indoor air concentration $I_i$ by the concentration in soil gas beneath the slab $S_i$. Both measurements use the same units, so the ratio $r_i = I_i / S_i$ has no units.[^background]

| Building | Indoor air (µg/m³) | Subslab gas (µg/m³) | Ratio |
|:---------|-------------------:|--------------------:|------:|
| A        |                  1 |                 100 |  1.0% |
| B        |                  1 |                 100 |  1.0% |
| C        |                 32 |                 800 |  4.0% |

Table: Synthetic concentrations of one compound, with one pair per building.

Give each building one vote and the mean is

$$
\bar{r} = \frac{0.01 + 0.01 + 0.04}{3} = 0.020.
$$

Add the concentrations before dividing and the pooled ratio becomes

$$
r_{\mathrm{pool}} = \frac{1 + 1 + 32}{100 + 100 + 800} = 0.034.
$$

![Building C carries one third of the weight in the mean and 80% in the pooled ratio.](weighting.svg)

## Finding F-001. Pooling changes the question {#F-001}

**Hypothetical classification** · Internal inconsistency. If an analyst promised equal weight per building but reported the pooled ratio, the answer would be 1.4 percentage points too high. Pooling is valid if the analyst intended to weight by subslab concentration.

**Criticality** · Undetermined. Assessing the impact would require a decision rule and evidence that the choice of calculation changes a decision.

### Repeat the calculation

~~~python
from statistics import mean

indoor = [1, 1, 32]
subslab = [100, 100, 800]
ratios = [i / s for i, s in zip(indoor, subslab)]

print(f"{mean(ratios):.1%}")                 # 2.0%
print(f"{sum(indoor) / sum(subslab):.1%}")  # 3.4%
~~~

[^background]: The numerator includes all indoor sources. The ratio alone cannot tell us how much of the compound entered from below the slab.
