# Literature review paragraphs by member A (task A-13)

Paragraphs for the joint literature review (task B-11). For each source: what it does, its method, its
result and how it relates to our question. Bibliographic data were checked against OpenAlex by DOI. The
descriptions of Cont and Bouchaud (2000), Chiarella, Iori and Perelló (2009) and Samanidou et al. (2007)
follow their published abstracts; no abstract of Lux and Marchesi (1999) is indexed, so its description
follows the paper together with its summary in Samanidou et al. (2007). Numbers from our own work come from
[docs/results.md](../docs/results.md), [docs/calibration.md](../docs/calibration.md) and
[docs/prereg.md](../docs/prereg.md). BibTeX entries: `report/references_A.bib`.

## Lux and Marchesi (1999): interacting traders and scaling

Lux and Marchesi (1999) ask whether the scaling laws of financial returns, fat tails and clustered
volatility, can arise from the interaction of traders rather than from the arrival of news. In their
multi-agent model, fundamentalists trade on the gap between price and fundamental value, while chartists
are either optimists or pessimists. Agents change their group with probabilities that depend on the
majority opinion among chartists and on the recent price trend, and move between the chartist and
fundamentalist strategies by comparing profits; the price adjusts to aggregate excess demand. The
fundamental value follows a Gaussian random walk, so the news has neither fat tails nor volatility
clustering. The simulated returns nevertheless show both, and they emerge from the switching between
groups: when the share of chartists rises above a critical level the market becomes temporarily unstable,
until fundamentalists pull it back. The chartists of our model follow this switching rule: the
probability of a change of sentiment is v1·(N_ch/N)·exp(∓U) with U = a1·x + (a2/v1)·(Δp/p), to which we
add the local coupling J·local on a ring of chartists. We change two things. Group sizes are fixed, so that
the critical point is controlled by J and not by the share of chartists, and the price is formed in a limit
order book instead of by excess demand. In the order book the price moves by fractions of a tick, so with
a2 = 1 the price term added only κ ≈ 0.004 to the global coupling and the main test had a power of about
0.05; Amendment 1 to the prereg therefore raised a2 to 30.

## Cont and Bouchaud (2000): herding and heavy tails

Cont and Bouchaud (2000) propose a simple model that links two phenomena: heavy tails in the distribution
of returns and herding among market participants. Agents are connected by a random communication
structure; agents in the same cluster act together, buying, selling or staying inactive, and the price
change is proportional to the aggregate demand. As the connectivity of the random graph approaches its
percolation threshold, the distribution of cluster sizes, and with it the distribution of price changes,
becomes heavy-tailed, in the form of an exponentially truncated power law similar to that observed in
high-frequency data. The model relates the excess kurtosis of returns to the order flow and to the tendency
of traders to imitate each other. For our project the paper supplies the idea that herding is governed by a
connectivity parameter with a critical value. Our local coupling J plays the role of their connectivity,
and our main hypothesis asks whether dealer hedging moves the critical value J_c. The difference is that
their network is static and drawn at random, whereas in our model imitation is a dynamic process on a ring
and is coupled to the price through the order book. Without dealers the critical coupling is not sharply
defined: the median J_c is 0.489 and its standard deviation across replications is 0.24, so a shift caused
by dealers has to be detected against a wide spread.

## Chiarella, Iori and Perelló (2009): heterogeneous trading rules in a limit order book

Chiarella, Iori and Perelló (2009) build an order-driven market in which traders set bids and asks and post
market or limit orders. Each agent's expectation of future returns has three components, fundamentalist,
chartist and noise, and agents differ in their time horizon, risk aversion and the weights of these
components; order sizes come from utility maximisation rather than being fixed at one unit. They find that
the chartist component is mainly responsible for the fat tails and volatility clustering of the simulated
prices, and that large price changes are likely to come from large gaps in the book. Of the models we
reviewed, theirs is the closest in design to ours: the same three kinds of behaviour, traded through a
continuous double auction with a limit order book. We need the order book because the Frey multiplier M = 1/(1 + λΓ) depends on the price
impact λ, which in a book follows from its depth instead of being a free parameter; we measure
λ = 0.0018 price units per lot. Their result on gaps also matches our calibration: when the minimum
quote of the market makers was lowered from 5 lots to 1, the book became thinner and the mean excess kurtosis
of returns rose from 0.43 to 11.5 (S&P 500: 15.7). Unlike their agents, our noise traders and chartists draw
order sizes mechanically, uniformly from 1 to 5 lots. Together with the tick of 0.1, this keeps the price
still in 52% of the steps and the volatility per step at 0.0014, a limitation of our calibration.

## Samanidou, Zschischang, Stauffer and Lux (2007): a review of agent-based models

Samanidou, Zschischang, Stauffer and Lux (2007) review agent-based models of financial markets studied by
economists and physicists, among them the Kim–Markowitz, Levy–Levy–Solomon, Cont–Bouchaud,
Solomon–Weisbuch, Lux–Marchesi and Solomon–Levy–Huang models. They note that early models aimed to
reproduce bubbles and crashes, while the universal statistical regularities of returns, such as power-law
tails with an index around three and the temporal scaling of volatility, came into focus only during the
1990s. Because these laws resemble the scaling of other systems with many interacting units, markets came
to be studied as multi-agent systems. The review gives our project its framing: we treat herding as a phase
transition of interacting traders and borrow the corresponding tools, the susceptibility
χ(J) = N_ch·Var(|m|) and the critical coupling J_c at its peak. It also mattered technically. In its
presentation of the Lux–Marchesi model (eq. 17) the price term of the chartist field is (a2/v1)·ṗ/p,
whereas the base code of our model used a2·v1·Δp/p, which at v1 = 0.1 is 100 times smaller. We corrected
the term before the pre-registration (prereg, section 2); since dealers influence herding only through this
term, the correction was a precondition for testing our question at all.

## Where our project stands

The models above explain fat tails and volatility clustering by interaction among traders, but none of them
contains traders whose orders are dictated by an option position. The literature on dynamic hedging (Frey
and Stremme, 1997; Gennotte and Leland, 1990; Baltussen et al., 2021) studies exactly such traders, but
without herding among the other participants. Our project connects the two lines: it puts delta-hedging
option dealers into a herding model with a limit order book and asks whether the sign of their gamma moves
the critical coupling of the herding transition.

## References

- Chiarella, C., Iori, G., & Perelló, J. (2009). The impact of heterogeneous trading rules on the limit
  order book and order flows. *Journal of Economic Dynamics and Control*, 33(3), 525–537.
  doi:10.1016/j.jedc.2008.08.001
- Cont, R., & Bouchaud, J.-P. (2000). Herd behavior and aggregate fluctuations in financial markets.
  *Macroeconomic Dynamics*, 4(2), 170–196. doi:10.1017/S1365100500015029
- Lux, T., & Marchesi, M. (1999). Scaling and criticality in a stochastic multi-agent model of a financial
  market. *Nature*, 397(6719), 498–500. doi:10.1038/17290
- Samanidou, E., Zschischang, E., Stauffer, D., & Lux, T. (2007). Agent-based models of financial
  markets. *Reports on Progress in Physics*, 70(3), 409–450. doi:10.1088/0034-4885/70/3/R03
