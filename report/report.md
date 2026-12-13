<div class="title-page">

# Option hedging as a hidden coupling

## How the gamma of option dealers changes the herding transition in an agent-based market

**Alexandra Doroshenko · Semen Burlakov · Gleb Nazarov**

Financial Mathematics, final project · HSE University, Faculty of Computer Science

December 2026

Repository: https://github.com/sasdoroshenko-cell/gamma-herding-abm

</div>


## 1. Introduction

Option dealers who delta-hedge their book have to trade the underlying asset whenever its price moves.
When they are short gamma, for example after selling options to clients, the hedge buys after a rise and
sells after a fall; when they are long gamma, it trades against the move. Theory shows that this feedback
multiplies price moves by M = 1/(1 + λΓ), above one for short gamma and below one for long gamma (Frey
and Stremme, 1997; Frey, 1998), and that nonlinear hedging demand can turn small shocks into crashes
(Gennotte and Leland, 1990). Empirically, the hedge rebalancing of option market makers is related to the
volatility of the underlying (Ni et al., 2021), and gamma hedging to intraday momentum (Baltussen et al.,
2021).

A second line of research explains fat tails and volatility clustering by herding. In agent-based models,
imitation among traders produces bursts of volatility (Lux and Marchesi, 1999), heavy tails appear when
the connectivity between traders approaches a critical value (Cont and Bouchaud, 2000), and the market
behaves like a system of interacting particles with a transition between a disordered and a herding state
(Samanidou et al., 2007). Both effects work through the same variable, the price trend that traders react
to, yet the two literatures study them separately.

We ask whether the sign of the dealers' gamma changes the critical strength of interaction J_c at which a
market with a limit order book switches to herding. Short-gamma hedging adds a trend-following flow; if
chartists react to the price trend, this flow acts as an extra coupling between them, and herding should
start at a weaker interaction. Long gamma should have the opposite effect.

To answer the question we build an agent-based market of 112 agents trading through a limit order book:
noise traders, fundamentalists, market makers, chartists whose sentiment spreads through a local coupling
J on a ring, and 12 option dealers who delta-hedge a ladder of at-the-money straddles. Three
configurations differ only in the sign of the dealers' book: short, none and long. The market is
calibrated to the shape of daily S&P 500 returns, and the size of the book is fixed in advance by the Frey
rule. For every configuration we sweep J over 21 values in 60 independent replications and locate J_c at
the peak of the susceptibility of the chartists' magnetisation. Three hypotheses were pre-registered
before the dealer was implemented: J_c(short) < J_c(none) < J_c(long) (main hypothesis MH); volatility
ordered as σ(long) < σ(none) < σ(short) at a fixed coupling (A1); and a larger hysteresis loop under short
gamma (A2).

None of the three hypotheses is supported. The mechanism is nevertheless visible: the hedge trades in the
intended direction, short gamma strengthens the price channel of the chartists by a factor of 1.10,
consistent with the Frey multiplier of 1.17, raises volatility by 19% and lowers the median J_c by 0.08.
All of these effects point the predicted way, but they lie within the spread between replications, and
long gamma has no measurable effect. With dealers at about 11% of the traded volume, hedging strengthens
the reaction of prices to herding but is too weak to shift the herding transition detectably. The contribution of the project
is to connect the two lines of research in one model and to test the connection by a pre-registered,
reproducible protocol that explains the size of the null result quantitatively.

Section 2 reviews the literature, Section 3 states the pre-registered hypotheses, Section 4 describes the
model, its calibration and the size of the dealers' book, Section 5 reports the tests and the sensitivity
analysis, and Section 6 concludes.

## 2. Literature review

We review fourteen sources in four groups: the stylized facts and the herding models our market builds on, order-driven markets and the calibration of agent-based models, the feedback from dynamic hedging, and the statistical methods of the tests. For each source we state what it does, its method and result, and how it bears on our question.

### 2.1 Stylized facts and herding in agent-based markets

Our model belongs to the agent-based literature that explains the statistical regularities of returns by interaction among traders. We start from the facts such a model has to reproduce and then turn to the herding models our chartists come from.

#### Cont (2001): stylized facts of asset returns

Cont (2001) presents a set of stylized empirical facts that emerge from the statistical analysis of price
variations across many kinds of financial markets: distributional and tail properties, extreme
fluctuations, and the linear and nonlinear dependence of returns over time and across assets. The emphasis
is on properties common to a wide variety of markets and instruments, and the paper shows how these
properties invalidate many standard statistical approaches to financial data. For our project the paper
supplies the targets of the calibration. We use two of its facts: volatility clustering, measured by the
mean autocorrelation of absolute returns over lags 1–20 (0.285 for the S&P 500 in 2015–2024), and heavy
tails, measured by the excess kurtosis (15.7). After calibration the model gives 0.213 and 11.5 on average
over 30 new seeds. A third fact, the absence of linear autocorrelation in returns, is not reproduced: the
lag-1 autocorrelation is +0.355 in the model against −0.135 in the data. The paper's warning about
statistical procedures also applies to us: with heavy tails the excess kurtosis of single runs ranges from
0.44 to 64.7, so we report its median and spread next to the mean.

#### Lux and Marchesi (1999): interacting traders and scaling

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

#### Cont and Bouchaud (2000): herding and heavy tails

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

#### Samanidou, Zschischang, Stauffer and Lux (2007): a review of agent-based models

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

### 2.2 Order-driven markets and the estimation of agent-based models

Two further choices shape our market: prices are formed in a limit order book, and the free parameters are calibrated by matching simulated moments to data.

#### Chiarella, Iori and Perelló (2009): heterogeneous trading rules in a limit order book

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

#### Franke and Westerhoff (2012): estimating a herding model by simulated moments

Franke and Westerhoff (2012) work with small agent-based models of fundamentalists and chartists in which
volatility is structural: it comes from the different noise levels in the demand of the two groups and
from their time-varying market shares. They compare several specifications of the switching between the
strategies and estimate each by the method of simulated moments, choosing moments that reflect the stylized
facts of daily returns of a stock index. Besides the usual quadratic loss, they count how often Monte Carlo
runs produce moments that all lie within their empirical confidence intervals. The model contest reveals a
strong role for a (tamed) herding component. The paper is the methodological reference for our calibration,
which is a simpler version of the same idea: two moments with fixed relative weights, a 5×5 grid over the
two market-maker parameters allowed by the prereg, and 10 runs per grid point, which lowered the criterion
from 1.01 to 0.14. Unlike them, we do not estimate the behavioural parameters of the traders: these were
fixed in the pre-registration, which allowed the calibration to change only the market makers, the share
and order prices of the noise traders and the initial book, and in the end only the market makers changed. Their
finding that herding is needed to match the data supports placing herding at the centre of our model.

### 2.3 Feedback from dynamic hedging

The second line of research concerns traders whose orders are dictated by an option position. Theory predicts how their hedging changes volatility and can cause discontinuous price moves; empirical work finds traces of this channel in real markets.

#### Frey and Stremme (1997): volatility under dynamic hedging

Frey and Stremme (1997) analyse how the demand generated by dynamic hedging strategies affects the
equilibrium price of the underlying asset. They derive an explicit expression for the transformation of
market volatility under such strategies: volatility increases and becomes time and price dependent. The
strength of the effect depends not only on the share of total demand that is due to hedging, but also on
the heterogeneity of the distribution of the hedged payoffs. They also discuss in what sense hedging
strategies derived under constant volatility can still be appropriate, although their implementation
violates that assumption. The paper is the theoretical basis of our mechanism and of auxiliary hypothesis
A1. Our multiplier M = 1/(1 + λΓ) is a local, discrete version of this feedback (section of member B), and
it was used to fix the book size before the runs. Their point about heterogeneous payoffs is visible in our
data: the dealers hold a ladder of straddles with different strikes and maturities, so the gamma of the
book is lower than that of at-the-money straddles, and the multiplier at n₀ is 1.17 instead of the designed
1.25. Their last question applies to our dealers directly: they hedge with Black–Scholes deltas computed
at a volatility that, in most steps, is the constant floor of 0.003 per step.

#### Frey (1998): option hedging by a large trader

Frey (1998) relaxes the assumption of standard derivative pricing that agents are price takers in the
market for the underlying, and asks whether a large trader whose trades move prices can still replicate
the payoff of a derivative. Extending earlier work of Jarrow to continuous trading, he characterises the
hedge by a nonlinear partial differential equation, proves results on the existence and uniqueness of its
solution, and compares the resulting strategies with standard Black–Scholes hedging in simulations. Our
dealers are such a trader taken together: with about 11% of the executed aggressive volume, their hedge
orders move the price by λ = 0.0018 per lot. They nevertheless hedge with standard Black–Scholes deltas
and ignore their own price impact, which is the benchmark strategy of the paper rather than its solution.
This is deliberate: real dealers rarely solve a large-trader problem, and the question of our project is
what their ordinary hedging does to the other traders. The local multiplier we use for the book size is
therefore an approximation, not a solution of Frey's nonlinear equation.

#### Gennotte and Leland (1990): hedging and crashes

Gennotte and Leland (1990) ask how the stock market crash of October 1987, which came without
significant news and was blamed on hedging strategies such as portfolio insurance, could follow from a
relatively small amount of selling. They build a rational-expectations model in which investors hold
different information and prices play an important role in shaping expectations: uninformed investors
cannot tell a price change caused by hedging from one caused by news and partly read it as information. In this model markets are much less liquid than
in traditional models, and discontinuities in the price ("crashes") can occur even with relatively little
hedging. The paper motivates our auxiliary hypothesis A2: hedging demand that grows nonlinearly with the
price move could turn a gradual herding transition into a discontinuous one. Our dealers differ from
their hedgers in two ways: their trades reach other agents only through prices, and our chartists follow
trends rather than infer information. With dealers at about 11% of the executed aggressive volume we find
no hysteresis (A2: Mann–Whitney p = 0.549, median loop areas 0.225 for short and none), which is
consistent with the information channel of Gennotte and Leland being absent from our model.

#### Ni, Pearson, Poteshman and White (2021): hedging and stock volatility

Ni, Pearson, Poteshman and White (2021) ask whether option trading affects the prices of the underlying
stocks. Earlier research had shown an informational channel: when option market makers hedge new option
positions, the information reflected in option trading is impounded into the stock price. This paper
provides evidence of a non-informational channel: the hedge rebalancing of option market makers affects
the volatility of stock returns and the probability of large stock price moves. It is the empirical
motivation for our auxiliary hypothesis A1, since in our model the only trace of the option book in the
stock market is exactly such rebalancing. It motivates the direction of the effect, not its size: none of
our parameters is taken from it. In our market short-gamma hedging raises median volatility by a factor of
1.19 [0.94; 1.44] at the base book, in the direction of their evidence but without statistical
significance, and across book sizes the effect is not monotone (F10).

#### Baltussen, Da, Lammers and Martens (2021): hedging demand and intraday momentum

Baltussen, Da, Lammers and Martens (2021) start from the same mechanism as our project: hedging a
short-gamma position requires trading in the direction of price movements and so creates momentum. Using
intraday returns on more than 60 futures on equities, bonds, commodities and currencies from 1974 to
2020, they document "market intraday momentum": the return over the last 30 minutes before the close is
positively predicted by the return over the rest of the day, and the predictability reverts over the
following days. They link this effect to the gamma-hedging demand of market participants such as option
market makers and leveraged ETFs. The paper is the empirical counterpart of our short configuration. In
our model short gamma likewise amplifies price moves: it strengthens the price channel of the chartist
field by a factor of 1.10 [1.01; 1.26] and raises median volatility by a factor of 1.19 [0.94; 1.44].
We ask a further question that their data cannot answer — whether this trend-following flow shifts the
coupling at which traders start to herd — and do not detect such a shift.

### 2.4 Statistical methods

Three methodological sources fix how the pre-registered hypotheses are tested and how volatility is measured in the presence of microstructure noise.

#### Jonckheere (1954): a test against ordered alternatives

Jonckheere (1954) proposes a distribution-free test for k independent samples when the alternative
specifies the order of the groups in advance. The statistic counts, over all pairs of samples taken in
the hypothesised order, how often an observation from the later sample exceeds one from the earlier
sample; it is equivalent to Kendall's rank statistic between the observations and the group order, and
under the null hypothesis it has a known mean and variance and is asymptotically normal. Because it uses
the predicted order, the test concentrates its power on that alternative, unlike an omnibus test of
equality such as Kruskal–Wallis. Our hypotheses MH and A1 predict an order of three configurations
(short, none, long), so the Jonckheere–Terpstra test is the main test of the project; the distributions of
J_c and σ are skewed, so a rank test suits them better than ANOVA. We compute an exact or permutation
p-value (10 000 permutations), report the normal approximation with a correction for ties for comparison,
and use Kendall's τ between the configuration order and J_c as an effect size (MH: J = 5268, p = 0.639,
τ = −0.020 [−0.130; 0.091]).

#### Holm (1979): a sequentially rejective multiple test procedure

Holm (1979) proposes a step-down version of the Bonferroni procedure for a family of m hypotheses: the
p-values are ordered, the smallest is compared with α/m, the next with α/(m − 1), and so on, until the
first hypothesis that is not rejected. He proves that the probability of rejecting at least one true
hypothesis remains at most α, as for the Bonferroni procedure, while the step-down procedure rejects at
least as often and is therefore more powerful. The proof rests only on the Bonferroni inequality, so it
holds whatever the dependence between the tests. Our three pre-registered tests (MH, A1, A2) form the
family. MH and A1 are not independent: the σ of A1 is measured in the same main-sweep runs at J_fix that
also enter χ(J) for MH. Holm's procedure controls the familywise error rate without assuming independence,
which is why we use it. With raw p-values of 0.639 (MH), 0.166 (A1) and 0.549 (A2), the Holm-adjusted
values are 1, 0.498 and 1, and no hypothesis is rejected at α = 0.05.

#### Aït-Sahalia, Mykland and Zhang (2005): sampling frequency and microstructure noise

Aït-Sahalia, Mykland and Zhang (2005) study volatility estimation from high-frequency prices observed
with market microstructure noise. In theory the sum of squared high-frequency log returns estimates the
variance; when the noise is present but not accounted for, they show that the optimal sampling frequency
is finite and derive it in closed form. Sparse sampling, however, discards most of the data, and they show
that modelling the noise and using all observations is better, even if the noise distribution is
misspecified. In our model, one-step returns at J_fix are dominated by price jumps between the best quotes
(prereg, section 10), a form of microstructure noise that is the same in all configurations. In the
pre-registered secondary analysis of A1 we use the simpler remedy, non-overlapping 10-step returns, rather
than modelling the noise; the 10-step σ shows the predicted direction more strongly
(σ(short)/σ(none) = 1.36 [0.86; 2.11], p = 0.093), though still without significance. Modelling the noise
explicitly, as the authors recommend, would be a natural refinement.

### 2.5 Where our project stands

The models above explain fat tails and volatility clustering by interaction among traders, but none of them
contains traders whose orders are dictated by an option position. The literature on dynamic hedging (Frey
and Stremme, 1997; Gennotte and Leland, 1990; Baltussen et al., 2021) studies exactly such traders, but
without herding among the other participants. Our project connects the two lines: it puts delta-hedging
option dealers into a herding model with a limit order book and asks whether the sign of their gamma moves
the critical coupling of the herding transition.

## 3. Hypotheses

This section follows [the English pre-registration](../docs/prereg_EN.md), section 5, with
Amendment 1 in section 11. The [Russian original](../docs/prereg.md) is binding. The labels are
**MH** (main hypothesis), **A1** and **A2** (auxiliary hypotheses). Their directions and tests were
specified before the full experiments; the results are reported in Section 5.

The three configurations have the same population of 112 agents. The 12 option dealers hold a short
book, an empty book (none), or a long book. The base book is n₀=240 straddles in total. The frozen model
uses a1=0.6, a2=30 and v1=0.1. Amendment 1 raises the number of independent replications in **each
main test to 60 per configuration**; the earlier figure of 30 in section 5 is superseded. The family
significance level is α=0.05, with Holm's correction across exactly MH, A1 and A2.

### 3.1 MH: dealer gamma shifts the critical herding coupling

**1. Directional statement.** The critical coupling is lower with short-gamma dealers and higher with
long-gamma dealers than without active dealers:

`J_c(short) < J_c(none) < J_c(long)`.

For each replication, the observable is the location of the susceptibility peak,
`J_c = argmax_J χ(J)`, where `χ(J)=N_ch·Var_t(|m_t|)` and
`m_t=(n_optimistic−n_pessimistic)/N_ch`, with N_ch=35. The time variance uses steps 501–1500.
The grid is J=0,0.1,…,2.0. An interior maximum is refined by the vertex of a parabola through the
maximum and its two neighbours. Thus a replication provides one J_c from its sweep, not 21
independent J_c observations. We use |m| to avoid inflating the susceptibility through sign flips
between ordered states. In this finite market J_c is an operational estimate of the herding transition.

**2. Rationale.** A short-gamma dealer buys after a price rise and sells after a price fall.
Its hedge therefore reinforces the price trend. Chartists respond to that trend through the field
term `(a2/v1)·Δp/p`, so the feedback can act as additional positive coupling: less local imitation J
should be needed for herding. Long-gamma hedging acts against the trend and should shift the transition
in the opposite direction. Dynamic-hedging feedback motivates this prediction, but does not by itself
prove an ordering of the finite-market susceptibility peaks. See
[Frey & Stremme (1997)](https://doi.org/10.1111/1467-9965.00036) and
[Gennotte & Leland (1990)](../docs/prereg_EN.md#8-references).

**3. Null and alternative.** H₀: the distributions of J_c in short, none and long are identical.
H₁: J_c is stochastically ordered as `short ≤ none ≤ long`, with at least one strict inequality.
Equivalently, writing F for a cumulative distribution function, the ordered alternative has
`F_short(x) ≥ F_none(x) ≥ F_long(x)` for all x, with strict inequality somewhere. This is an
alternative about distributions, not merely about three sample medians.

**4. Test.** One-sided Jonckheere–Terpstra test with group order **short, none, long** and
10 000 label permutations. The statistic counts cross-group ordered pairs, assigning one half to
ties. Its permutation p-value enters the three-test Holm family. Report the two median differences
`med J_c(none)−med J_c(short)` and `med J_c(long)−med J_c(none)`, and Kendall's τ between the
configuration order and J_c, each with a 95% bootstrap interval over independent replications.

### 3.2 A1: short gamma raises volatility and long gamma lowers it

**1. Directional statement.** At the same fixed coupling J_fix=1.0 and base book n₀,

`σ(long) < σ(none) < σ(short)`.

Each observation is one run's standard deviation of one-step log returns after burn-in.
The common runner uses the 1000 recorded prices at indices 500–1499, giving 999 log returns;
σ uses the sample standard deviation. J_fix is fixed before the full runs from the none debug
sweep, as the first grid point where mean |m| reaches 0.8. It is not selected by the volatility results.

**2. Rationale.** The local feedback relation is
`ΔS=λ(ε−Γ_book·ΔS)`, giving `M=1/(1+λΓ_book)` relative to the price move without hedging.
If the denominator is positive, M>1 for short gamma and M<1 for long gamma. Under the local
approximation this predicts amplification and damping of fluctuations, respectively.
[Frey & Stremme (1997)](https://doi.org/10.1111/1467-9965.00036) provide the theoretical
motivation; [Ni et al. (2021)](https://doi.org/10.1093/rfs/hhaa082) provide empirical evidence
for a non-informational hedging channel affecting stock-return volatility. The prediction is conditional
on the local approximation; an endogenous limit order book need not preserve its simple scaling.

**3. Null and alternative.** H₀: the distributions of σ in long, none and short are identical.
H₁: σ is stochastically ordered as `long ≤ none ≤ short`, with at least one strict inequality
(`F_long(x) ≥ F_none(x) ≥ F_short(x)` for all x, strict somewhere).

**4. Test.** One-sided Jonckheere–Terpstra test with group order **long, none, short**, using
10 000 label permutations and Holm adjustment with MH and A2. There are 60 independent valid runs
per group. Report the ratios of medians `med σ(short)/med σ(none)` and
`med σ(none)/med σ(long)` with 95% bootstrap intervals, resampling each configuration independently.
Equal replication numbers do not imply paired observations because the seed streams are disjoint.

### 3.3 A2: short gamma increases hysteresis

**1. Directional statement.** The area of the herding hysteresis loop is greater with short-gamma
dealers than without active dealers:

`A(short) > A(none)`.

The loop area is `A=Σ_J |m_up(J)−m_down(J)|·ΔJ`, with ΔJ=0.1. Here m_up and m_down denote
the **mean absolute magnetisation** at each level, not the signed mean. Within each long simulation,
J increases from 0 to 2 and then decreases to 0 without resetting the market. Each level lasts 200
steps; the first 50 are discarded and the remaining 150 enter its mean. A 500-step burn-in at J=0
precedes the first level. One entire loop supplies one observation.

**2. Rationale.** Gamma changes with moneyness and maturity, so short-gamma hedging creates nonlinear
positive feedback. As λ|Γ_book| approaches one, the local short-gamma multiplier becomes large.
This motivates the prediction that the market retains ordered states differently on upward and
downward sweeps, increasing the loop area. [Gennotte & Leland (1990)](../docs/prereg_EN.md#8-references)
show how hedging demand can support discontinuous price responses in a different market model.
That result motivates A2; it does not establish that our market must exhibit hysteresis. A positive
finite-sweep loop area alone is also not proof of a first-order phase transition.

**3. Null and alternative.** H₀: the distributions of loop area A in short and none are identical.
H₁: A(short) is stochastically larger than A(none), i.e. `F_short(x) ≤ F_none(x)` for all x,
with strict inequality somewhere. Long-gamma loops are descriptive and do not enter this test.

**4. Test.** One-sided Mann–Whitney U test, with **short greater than none**, using 60 independent
valid loops per group. The p-value enters the same Holm family. Report the probability-of-superiority
effect `U/(n_short·n_none)` (including one half of the tie probability) and
`med A(short)−med A(none)`, with 95% bootstrap intervals. Without a common distributional shape,
the rank comparison should not be described as a test of medians alone.

### 3.4 Shared protocol and the scope of Amendment 1

- **Replication and uncertainty.** Every simulation has its registered seed. Observations for
  inference are independent runs or loops, not dependent time steps. Effect-size intervals use
  10 000 independent bootstrap resamples and the fixed analysis seed.
- **Multiplicity.** Apply Holm's step-down correction to the three primary p-values at familywise
  α=0.05. Report the statistic, unadjusted and adjusted p-values, effect sizes with intervals,
  actual sample sizes and a verbal conclusion, including negative results.
- **Failures.** A failed point is omitted from its χ curve and explicitly counted. A replication
  with more than three failed grid points is replaced by the next replication in the seed stream.
  For A1/A2, a failed run/loop is replaced by the next seed. A J_c peak on an edge is retained at
  that edge and flagged; removing edge peaks is a separate exploratory check.
- **Amendment 1.** The pre-full-run change is a2: 1→30, 30→60 replications for the main tests,
  and the new J_ref rule: the largest point left of the mean χ peak with χ no greater than half
  its maximum, falling back to J=0. J_ref=0 and J_fix=1.0 serve different purposes. a1=0.6,
  v1=0.1, the three hypotheses, their directions and tests, α and Holm remain unchanged.
- **Separate analyses.** Section 10's σ of non-overlapping 10-step returns is a pre-declared
  secondary A1 analysis, outside the Holm family. Book-size sensitivity and F10 are exploratory,
  with 30 valid runs per configuration and size, including the first 30 at n₀. They do not replace
  the 60-run primary A1 test or change its interpretation.

The amendment's realistic power scenario (only short gamma affects the price channel) gave power
about 0.53 at α=0.05 and 0.34 at α/3, before the full experiment. The conclusion therefore remains
conditional on finite sample size and the strengthened chartist price response. A failure to reject
H₀ should be reported as an effect not detected under this design, not as proof that no effect exists.

## 4. The model

### 4.1 Overview

We study an artificial stock market in which agents trade one risky asset through a limit order book.
The market contains 112 agents of five types (Table 1). Noise traders, fundamentalists, chartists and
market makers form the market of the base model; option dealers are our addition. The dealers are present
in every configuration, so the population is identical whether or not they hold options.

**Table 1. Population.**

| Type | Number | Share | Role |
|---|---|---|---|
| Noise traders | 30 | 26.8% | random orders on both sides |
| Fundamentalists | 20 | 17.9% | trade towards the fundamental value |
| Chartists | 35 | 31.3% | optimists buy, pessimists sell; sentiment spreads by herding |
| Market makers | 15 | 13.4% | quote both sides every step |
| Option dealers | 12 | 10.7% | delta-hedge a book of straddles |

Every type makes up more than 10% of the population. One simulation step runs as follows: the state of
the market is recorded; chartists revise their sentiment; all agents act once in random order; dividends
and interest are paid; a new dividend is drawn. A run lasts 1500 steps, of which the first 500 are
burn-in (the run protocol is described in Section 5.1).

### 4.2 Exchange

Orders are matched in a continuous double auction with price priority, and a trade is executed at the
price of the resting order. A market order walks the book until its volume is filled. The market price is
the mid-point of the best bid and ask, rounded to the tick of 0.1. The initial book holds 1000 orders whose
prices are drawn from N(75, 25) and N(125, 25); orders priced at or below 100 become bids and the rest
asks, with sizes uniform on 1–5 lots. The asset pays a dividend that starts at 0.05 per step and follows
D_{t+1} = D_t·exp(ε), ε ~ N(0, 0.005); with the risk-free rate r = 5·10⁻⁴ per step the fundamental value
is close to D/r = 100. Trading is free of transaction costs.

**What the matching mechanism rules out.** There is no auctioneer and no market-clearing price: every
trade happens at the price of an order resting in the book, and the price moves only when orders execute
against the book or the best quotes change. Price impact is therefore not a parameter but follows from
the depth of the book, which is what the Frey multiplier needs. The mechanism also rules out trading
between the quotes without an order there, hidden orders, latency and fees; within a price level there is
no time priority (see the simplifications below).

### 4.3 Traders without options

**Noise traders** choose a side with probability 1/2 and in each step send a market order (15%), a limit
order (35%), cancel one of their orders (35%) or do nothing (15%). A limit order is placed inside the
spread with probability 0.35 and otherwise at an exponentially distributed distance (mean 2.5) behind the
best price; sizes are uniform on 1–5 lots.

**Fundamentalists** compare the price p with the fundamental value p_f. If p_f is above the best ask they
buy at market or post a sell limit above p_f, and symmetrically below the best bid; inside the spread they
post a buy limit below p_f or a sell limit above p_f. Their order size grows with the gap, about one lot per 0.5% of
mispricing and at most 5 lots.

**Chartists** are either optimists, who buy, or pessimists, who sell; they trade like noise traders but on
the side given by their sentiment. Following Lux and Marchesi (1999), a chartist switches sentiment in a
step with probability

  P(optimist → pessimist) = v1·(N_ch/N)·exp(−U),  P(pessimist → optimist) = v1·(N_ch/N)·exp(U),

where N_ch = 35 is the number of chartists, N = 112 the number of agents and U the field

  U = a1·x + (a2/v1)·(Δp/p) + J·local.

Here x = (n_opt − n_pess)/N_ch is the global opinion of the chartists, Δp/p the last relative price change,
and local the mean sentiment (±1) of the four nearest chartists on a ring, two on each side. The form of
the price term follows Samanidou et al. (2007, eq. 17). The weight of the global opinion, a1 = 0.6, lies
below the mean-field threshold a1 = 1 at which the global term alone produces a transition, so herding
appears only when the local coupling J is strong enough. The price weight a2 = 30 was set by Amendment 1
to the pre-registration: in an order book the price moves by fractions of a tick, and with a2 = 1 the price
term was too weak for any dealer effect to be detectable. The revision rate is v1 = 0.1.

**Market makers** quote both sides in every step, one tick outside the best prices. Their quoted sizes are
max(min_quote, softlimit − 1 − position) on the bid and max(min_quote, softlimit − 1 + position) on the
ask, and both quotes are shifted in the same direction against the accumulated position by at most one
spread width. The quoting obligation min_quote keeps at least one lot on each side even at the inventory
limit, which makes an empty side rare but not impossible: in all failed runs the market makers were close
to their inventory limit and quoted a single lot on the side that then emptied. The two parameters
softlimit = 100 and min_quote = 1 were estimated in the calibration (Section 4.5).

**Simplifications of the market mechanics.** The order book of the base model differs from an exchange in
a few details, which we keep because the market was calibrated with them. Orders at the same price are
executed newest first, so there is price priority but no time priority. Filled orders stay in the agents'
lists of their orders; a cancellation that picks such an order does nothing, so the effective cancellation
rate of noise traders is about 20% per step rather than 35%. With a spread of one tick, a limit order drawn
"inside the spread" is rounded to the best price, and about 14% of the limit orders of noise traders and
chartists execute on arrival; the order-flow journal counts them as aggressive. The mid-price is rounded to
the tick, and a mid-point that falls between two ticks is rounded up or down without a systematic drift;
in test runs this rounding accounts for roughly a quarter of the variance of one-step price changes, which
enters both the chartists' price term and the one-step volatility of A1. Finally, agents face no budget or
short-sale constraints: no decision depends on cash, and dividends and interest are paid with the correct
sign on negative positions. All of these features are identical in the three configurations, so they do
not bias the comparison between short, none and long.

### 4.4 Option dealers

**Book.** The 12 dealers are identical and share a book of n₀ = 240 at-the-money straddles, a call and a
put with the same strike. A straddle near the money has the largest gamma and a small delta, so it gives
the dealer a gamma exposure with little directional position. The delta is not exactly zero: with
per-step rates the drift term (r − q)·T is comparable to σ√T, and a straddle struck at the current price
starts with a delta between about −0.18 and +0.19, depending on the dividend yield of the run. Each dealer holds a ladder: every 15 steps
it opens a straddle with maturity 60 steps and strike equal to the current price, and it closes a straddle
5 steps before expiry, so the book contains 3–4 straddles of different ages (20 straddles per dealer, 5
in each issue). At the start the full ladder is already in place, struck at the initial price. The
counterparties of the options are clients outside the model: premiums and close-out values change only
the dealer's cash and never reach the order book. Closing a straddle does, however, release its hedge:
the book delta jumps, and the dealer unwinds the stock position accumulated over the straddle's life with
one market order in that step. These close-out steps carry about a third of the dealers' volume (36% for
short and 27% for long gamma in a test run at J = 1), and for short gamma the unwind trades against the
trend that the hedge followed before. The size n₀ was fixed in advance by the Frey rule
λ·|Γ_book| = 0.2 (Section 4.6).

**Pricing.** Options are valued by Black–Scholes with a dividend yield q = D_t/p_t and r = 5·10⁻⁴ per
step. For a straddle with strike K and remaining maturity T,

  Δ_straddle = e^(−qT)·(2N(d₁) − 1),  Γ_straddle = 2e^(−qT)·φ(d₁)/(pσ√T),
  d₁ = [ln(p/K) + (r − q + σ²/2)T]/(σ√T).

The volatility σ is the standard deviation of the last 50 log returns, with a floor of 0.003 per step:
without a floor the gamma of an at-the-money option grows without bound while the price stands still. In
the calibrated market the volatility of a run is below the floor in 97% of the runs of the main
experiment, so the dealers price with σ = 0.003 in most steps, and the gamma of their book is driven by the
moneyness and maturity of the straddles rather than by volatility.

**Hedging.** In every step a dealer computes the delta Δ_book and gamma Γ_book of its book and sends a
market order of round(−Δ_book − position) lots, which brings its stock position to minus the book delta.
The size of the hedge order is not limited. The three configurations differ only in the sign of the book:

**Table 2. Configurations.**

| Configuration | Book | Γ_book | Hedge after a price rise |
|---|---|---|---|
| short | dealers sold n₀ straddles | < 0 | buy (with the trend) |
| none | empty book; dealers do not trade | 0 | — |
| long | dealers bought n₀ straddles | > 0 | sell (against the trend) |

**How dealers reach herding.** Dealers never interact with chartists directly. After a price change Δp
the book delta changes by about Γ_book·Δp, and the hedge sends an order of −Γ_book·Δp lots. With short
gamma this order follows the move; it executes against the book and pushes the price further by λ per lot,
where λ is the price impact of one lot. In a local approximation the price move is multiplied by
M = 1/(1 + λΓ_book) (Frey and Stremme, 1997; derivation in Section 4.6), which is above one
for short gamma and below one for long gamma. The amplified price change enters the chartists' field
through the price term (a2/v1)·Δp/p. Because herding itself moves the price, this term contains a
component κ·m proportional to the chartist magnetisation m: we measure the strength of this price channel
as κ = (a2/v1)·b, where b is the least-squares slope of the one-step log return on m. The price channel
then acts like an addition to the global coupling a1. Short gamma should strengthen it, so that herding
needs a weaker local coupling, and long gamma should weaken it. This is the reasoning behind the main
hypothesis J_c(short) < J_c(none) < J_c(long).

### 4.5 Calibration to the S&P 500

The data are daily closing prices of the S&P 500 (^GSPC) from Yahoo Finance for 2015–2024: 2516 prices
and 2515 log returns. The mean ACF of absolute returns over lags 1–20 is 0.285486 and the excess kurtosis is
15.721439. Excess kurtosis is the fourth central moment divided by the squared variance, minus three,
without bias correction, identically for the data
and the simulations. Missing trading observations are not interpolated.

Two permitted market-maker parameters were estimated: the soft inventory limit and the minimum quote.
The 5×5 grid contains 25 combinations, each with 10 independent debug runs without dealers at the
preliminary J_ref = 0. All other parameters, including a1 = 0.6, a2 = 30 and v1 = 0.1, are fixed. Each
run has 1500 steps, the first 500 of which are discarded. The criterion is the sum of squared relative
deviations of the two mean simulated moments from the empirical ones.

The selected values are `mm_softlimit = 100, mm_min_quote = 1`. An additional constraint checks that the
peak of the mean χ without dealers stays inside the J grid and not below 0.3. With three debug seeds per
point the peak lies at J = 0.3; after the selection, a check with ten seeds put it at J = 0.5. The
constraint is therefore satisfied, although the exact position of the peak depends on the sample of
simulations. The parameters were not changed after this additional check.

On 30 new seeds the mean ACF(|r|) is 0.213149 and the kurtosis is 11.495865; before calibration they were
0.212214 and 0.432154. The criterion fell from 1.011652 to 0.136444, i.e. by 86.51%. This gain comes
almost entirely from kurtosis. Volatility clustering is reproduced qualitatively, but its average
strength remains below the target. Figure F1 compares the ACFs and Figure F2 the distributions on the
original and standardized scales. The band in F1 shows the spread across runs, not a confidence interval.

The minimum quote of one lot is the lower grid boundary. The search establishes the best tested
combination only. The selected_recheck stage reuses grid seeds 0–9. The separate validation uses
replications 30–59. The empirical target also depends heavily on March 2020. Excluding returns dated
in that month after computing daily log returns reduces excess kurtosis from 15.72 to 3.82.
We retained the full period for calibration.

Simulated excess kurtosis varies substantially: its median is 4.484757, the standard deviation across runs 16.044089 and the range
0.439292–64.698504. Matching the means therefore does not mean that a typical run reproduces the tails of
real returns. The check on new seeds measures robustness to the model's randomness; it is not an
out-of-sample check on a new market period. Files F1/F2 and the table of moments are in `docs/`.

![F1](../docs/F1_calibration_acf.png)

**Figure F1.** Volatility clustering: autocorrelation of absolute log returns at lags 1–50 for the S&P 500 (daily closes 2015–2024), for the model before calibration (30 debug runs) and for the calibrated model (30 held-out debug runs); model runs without dealers at J = J_ref = 0. The band is the 5–95% range across the calibrated runs, not a confidence interval; the calibration targets lags 1–20 (left of the dotted line).

![F2](../docs/F2_calibration_distribution.png)

**Figure F2.** Distribution of returns: S&P 500 daily log returns and one-step log returns of the calibrated model (30 runs without dealers, J = 0), log density. Left: raw returns, which keep the difference in level; right: each series divided by its own standard deviation, which compares the shape of the tails.

**What the calibration does not reproduce.** The model's volatility per step is about 0.001386, against 0.011270 in the daily data. Its level was not
calibrated: a discrete price grid, small orders and 52% zero returns set a different scale. A step is
interpreted as a short intraday interval, but its length in minutes is not identified. Comparing ACFs
across different time scales is therefore a check of stylized facts.

Moreover, the lag-1 ACF of raw model returns is about 0.355, against −0.135 in the data. A good kurtosis
does not remove this mismatch. The real series is longer and contains regime changes; the model does not
reproduce the S&P 500 exactly. Conclusions about dealers are conditional on the strengthened reaction of
chartists, a2 = 30, adopted before the main runs on the basis of the power check. In the full sweep,
one long run at n₀ and two short runs at 4n₀ failed, all away from J_fix. They remain reported in
[the full-run results](../docs/results.md). Successful J_fix runs do not establish stability over the
whole grid, and the negative main tests do not establish an absence of small effects.

### 4.6 Price impact, the Frey multiplier and the size of the book

From 10 runs without dealers at the preliminary J_ref = 0, the estimate `λ = mean((FVS(Q) − spread)/Q)`,
Q ∈ {10, 20, 50}, equals 0.001801277 price units per lot. For an at-the-money straddle with S = K = 100
and T = 32.5 steps, the dealer's actual volatility floor applies: max(σ_model, 0.003) = 0.003. With
r = q = 0.0005 the gamma of one straddle is 0.458991 lots per price unit. Hence
`n₀ = 0.2/(λ Γ_straddle) = 241.9054`, which rounds to the nearest multiple of 12 as **240**. The resulting
λ|Γ| = 0.198425 is close to the target 0.2. Had the team changed the final J_ref, the calculation would
have been repeated at it without re-optimising the parameters.

The frozen estimate subtracts the full-run mean spread from sampled FVS values. Using spreads
at the same observation times gives λ ≈ 0.001863 and still rounds to 240 straddles. FVS measures
the cost of walking both sides of the book. In a separate diagnostic, the immediate midpoint
response per lot to a buy order was about 41%, 30% and 21% of the corresponding FVS slope for
10, 20 and 50 lots. At the F10 base short gamma of −77.23, varying λ from 0.0010 to 0.0024
moves M from 1.084 to 1.228. This range illustrates sensitivity to the impact measure.

At the preliminary J_fix = 1.1, 30 debug runs were made for each of short, none and long. No run failed.
The median κ values were 0.174268, 0.168298 and 0.118545; the correlation of the hedge flow with the
previous price move is positive for short and negative for long. Dealers account on average for 9.89%
and 9.43% of the executed volume, counted before buy and sell flows within a step net out. These checks
are not the main hypothesis tests.

An extended sweep without dealers (10 seeds per J) kept J_ref = 0 and refined the preliminary J_fix to
1.0. At this value an additional check with 30 seeds per configuration again gave 0/90 failed runs and
the correct order of κ: 0.139149 > 0.121144 > 0.100690. Dealers' mean shares of volume were 10.17%
(short) and 9.96% (long). The final J_fix = 1.0 was confirmed by the team (prereg change log,
2 December 2026).

Let ε be the external signed order flow, λ the local price impact of one lot, and Γ the signed gamma of
the whole book. In the local approximation the additional delta-hedging flow equals `−Γ ΔS`, and the
price move is `ΔS = λ(ε − Γ ΔS)`. Hence

`ΔS = [1/(1 + λΓ)] λ ε`, i.e. `M = 1/(1 + λΓ)`.

With short gamma (Γ < 0) the feedback amplifies the move; with long gamma (Γ > 0) it dampens it, as long
as the denominator stays positive. λ and Γ have reciprocal units, so M is dimensionless. This is a
discrete local approximation, not a solution of the nonlinear equation for a large hedger in Frey (1998).

The module `frey/feedback.py` computes λ, Γ and M from the journal of every step. The predictive
comparison uses λ from the independent 'none' configuration. The mean of M is a heuristic for the ratio
of volatilities; the root mean square of M additionally requires the external shock and the multiplier
to be independent. If the denominator is not positive, the whole prediction is declared invalid.
Synthetic checks confirm the correct signs, the analytical multipliers and that no unstable steps are
silently dropped.

### 4.7 Order parameter

The state of herding is measured by the magnetisation of the chartists, m_t = (n_opt − n_pess)/N_ch. For
each J we compute the susceptibility χ(J) = N_ch·Var_t(|m_t|) over the steps after burn-in; it peaks where
the fluctuations of the herd are largest, and the location of the peak, J_c, is the critical coupling of
the replication (refined by a parabola through the three points around the maximum). The absolute value
is used because in the ordered phase of a finite system the sign of m flips between the two herds, which
would inflate Var(m) after the transition.

### 4.8 Algorithms

The three procedures below are the ones that cannot be read off the description directly. Names in
brackets point to the code.

**Algorithm 1. One simulation step** (`AgentBasedModel/simulator/simulator.py`, `Simulator.simulate`).

```text
record the state: price p_t (mid-point), agent types and sentiments
for each chartist i:
    x     <- (n_opt - n_pess) / N_ch                       # snapshot at the start of the step
    local <- mean current sentiment (+1 / -1) of the 4 ring neighbours
    U     <- a1 * x + (a2 / v1) * (p_t - p_{t-1}) / p_t + J * local
    switch optimist -> pessimist with probability v1 * (N_ch / N) * exp(-U)
    switch pessimist -> optimist with probability v1 * (N_ch / N) * exp(+U)
shuffle all 112 agents; each acts once (posts, cancels or executes orders; dealers hedge)
record signed and gross executed order flow for the step
pay the dividend D_t per share held and interest r on cash
draw D_{t+1} = D_t * exp(eps),  eps ~ N(0, 0.005)
```

**Algorithm 2. One step of a dealer** (`AgentBasedModel/agents/dealer.py`, `Dealer.call`).

```text
if one side of the order book is empty: log the skip, advance t and return
p     <- mid-price;  append p to the dealer's price history
sigma <- max(sample std of up to 50 log returns, 0.003),
         using 0.003 if fewer than two returns are available
for each live straddle with T = expiry - t <= 5:                # close 5 steps before expiry
    cash += sign * q * BS_straddle_price(p, K, T, r, q_div, sigma);  remove it
if sign != 0 and t > 0 and t mod 15 == 0:                                # new straddle every 15 steps
    K <- round(p, 0.1);  cash -= sign * q * BS_straddle_price(p, K, 60, r, q_div, sigma)
    add the straddle (K, expiry t + 60, quantity q)
Delta_book <- sign * sum over straddles of q * Delta_straddle(p, K, T, r, q_div, sigma)
Gamma_book <- sign * sum over straddles of q * Gamma_straddle(p, K, T, r, q_div, sigma)
order <- round(-Delta_book - position)                     # target position = -Delta_book
send a market buy of order lots if order > 0, a market sell of -order lots if order < 0
log p, sigma, Delta_book, Gamma_book, order and the unfilled part; advance t
```

Here sign = −1 for short, +1 for long and 0 for none; q = 5 straddles per issue for each dealer, and
q_div = D_t/p is the dividend yield.

**Algorithm 3. The critical coupling of one replication** (`analysis/susceptibility.py`,
`critical_coupling`).

```text
for each J in 0, 0.1, ..., 2.0:                            # 21 separate simulations
    run 1500 steps; if the run failed, leave the point out
    m_t <- (n_opt - n_pess) / N_ch for steps 501..1500
    chi(J) <- N_ch * Var_t(|m_t|)
J* <- the grid point with the largest chi
if J* is the first or last completed point:
    J_c <- J*, flagged as an edge peak
else:
    fit a parabola to J* and its nearest completed neighbours
    use the vertex if the parabola is concave, clipped to those neighbours
```

### 4.9 Base model and changes

The exchange and the four types of traders without options come from the agent-based market of A's
coursework. Before the pre-registration we made the following changes: the price term of the chartist
field was corrected from a2·v1·Δp/p to (a2/v1)·Δp/p, which at v1 = 0.1 is 100 times larger; market makers
now shift both quotes in the same direction against their position and always quote at least min_quote
lots, whereas the original version moved bid and ask in opposite directions and stopped quoting at the
inventory limit; chartists sit on a ring of their own instead of a ring through all traders; the exogenous
price shock of the original runs was removed; the population was raised from 9 agents to 100. After
registration we added a journal of the aggressive order flow per agent type, on which the measures of F3
and the estimate of λ are based, the Black–Scholes module (`options/`) and the 12 option dealers, which
brought the population to 112 as fixed in the pre-registration.

### 4.10 Parameters

All values are taken from the code (`AgentBasedModel/`, `options/`, `experiments/config.py`) as frozen
under the tag `config-v1`. The final n₀, J_fix and J_ref were recorded in the change log of
`docs/prereg.md` on 2 December 2026 and entered into `experiments/config.py` before the tag.

**Source of each value:**

- **data**: estimated by calibration to daily S&P 500 returns (`docs/calibration.md`);
- **literature**: the form of a rule or a value from a published model;
- **base model**: default of the base agent-based model, unchanged;
- **prereg**: chosen and fixed in `docs/prereg.md` before the full runs;
- **Amendment 1**: changed by Amendment 1 to the prereg (section 11) before the full runs;
- **prereg rule**: not chosen but computed by a rule fixed in the prereg.

#### 4.10.1 Population (112 agents)

| Type | Number | Share | Source | Where in the code |
|---|---|---|---|---|
| Noise traders (`Random`) | 30 | 26.8% | prereg | `MarketConfig.n_random` |
| Fundamentalists (`Fundamentalist`) | 20 | 17.9% | prereg | `MarketConfig.n_fundamentalist` |
| Chartists on the ring (`Chartist`) | 35 | 31.3% | prereg | `MarketConfig.n_chartist` |
| Market makers (`MarketMaker`) | 15 | 13.4% | prereg | `MarketConfig.n_market_maker` |
| Option dealers (`Dealer`) | 12 | 10.7% | prereg | `MarketConfig.n_dealer` |

Each type makes up at least 10% (assignment requirement, section 2.2). Dealers are present in all
configurations; in the none configuration their book is empty and they do not trade.

#### 4.10.2 Exchange and fundamental value

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Matching | continuous double auction with a limit order book, price priority, execution at the price of the resting order | base model | `ExchangeAgent.limit_order`, `market_order` |
| Market price | mid-point of the spread, rounded to the tick | base model | `ExchangeAgent.price` |
| Tick size | 0.1 | base model | rounding in `Trader._buy_limit` etc. |
| Initial price | 100 | base model | `ExchangeAgent(price=100)` |
| Initial book | 1000 orders, 500 each with prices from N(75, 25) and N(125, 25); orders priced at or below 100 become bids, above 100 asks; size uniform on 1–5 lots; these orders have no owner and are never cancelled | base model | `ExchangeAgent._fill_book`, `MarketConfig.book_volume` |
| Risk-free rate r | 5·10⁻⁴ per step (on agents' cash) | base model | `ExchangeAgent(rf=5e-4)` |
| Initial dividend | r · 100 = 0.05 per step | base model | `ExchangeAgent.__init__` |
| Dividend process | D_{t+1} = D_t · exp(ε), ε ~ N(0, 0.005) | base model | `ExchangeAgent._next_dividend` |
| Fundamental value | discounted known dividends plus a perpetuity; with one known dividend ≈ D/r = 100 | base model | `Fundamentalist.evaluate` |
| Transaction costs | 0 | base model | `ExchangeAgent(transaction_cost=0)` |
| Initial cash | 1000 (dealers 10⁶, so that their equity never crosses zero: an agent's return is divided by its equity) | base model / prereg | `MarketConfig.cash`, `dealer_cash` |

#### 4.10.3 Noise traders

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Side | buy or sell with probability 1/2 | base model | `Random.call` |
| Action per step | market order 15%, limit order 35%, cancel own order 35%, nothing 15% | base model | `Random.call` |
| Limit price | 35%: uniform inside the spread; 65%: behind the best price at an exponential distance with mean 2.5 | base model | `Random.draw_price`, `draw_delta` |
| Order size | uniform on 1–5 lots | base model | `Random.draw_quantity` |

#### 4.10.4 Fundamentalists

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Known future dividends | 1 | base model | `Fundamentalist(access=1)` |
| Order size | min(round(\|p_f − p\| / p / 0.005), 5): about 1 lot per 0.5% gap between price and fundamental value, at most 5 | base model | `Fundamentalist.draw_quantity` |
| Action per step | 55% trade, 45% cancel own oldest order | base model | `Fundamentalist.call` |
| Trading rule | if p_f is above the best ask: market buy or sell limit above p_f (equally likely); below the best bid: the mirror image; inside the spread: buy limit below p_f or sell limit above p_f; distance from p_f exponential with mean 2.5 | base model | `Fundamentalist.call` |

#### 4.10.5 Chartists

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Sentiment field | U = a1·x + (a2/v1)·(Δp/p) + J·local; x the global chartist opinion, local the mean sentiment of ring neighbours | literature (Lux & Marchesi, 1999; price term: Samanidou et al., 2007, eq. 17) | `Chartist.sentiment_field` |
| Switching probability per step | v1 · (N_ch / N) · exp(∓U) | literature (Lux & Marchesi, 1999) | `Chartist.change_sentiment` |
| a1, weight of the global opinion | 0.6 | prereg (below the mean-field threshold a1 = 1, so that the transition is driven by the local coupling J) | `experiments/config.py: BASE` |
| a2, weight of the price trend | 30 | Amendment 1 (at a2 = 1 the power of the main test ≈ 0.05; `docs/power.md`) | `BASE` |
| v1, revision frequency | 0.1 | base model | `BASE` |
| Ring neighbours | 2 on each side, chartists only | prereg | `MarketConfig.ring_radius`, `build_market` |
| Local coupling J | grid 0–2 in steps of 0.1 (experimental variable) | prereg | `experiments/config.py: J_GRID` |
| Action per step | optimists buy, pessimists sell: market order 15%, limit order 35%, cancel own latest order 35% | base model | `Chartist.call` |
| Order price and size | as for noise traders | base model | `Random.draw_price`, `draw_quantity` |

#### 4.10.6 Market makers

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Quotes | both sides every step, one tick outside the best prices; both quotes shifted against the accumulated position by at most one spread width | correction of the base model (prereg, section 2) | `MarketMaker.call` |
| Quote size | max(min_quote, softlimit − 1 ∓ position) | base model + quoting obligation | `MarketMaker.call` |
| `mm_softlimit` | 100 | data (5×5 grid; the value coincided with the original one) | `BASE` |
| `mm_min_quote`, quoting obligation | 1 (was 5) | data (calibration to excess kurtosis and ACF(\|r\|)) | `BASE` |

#### 4.10.7 Option dealers

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Configurations | short (sold the book), none (empty book), long (bought the book) | prereg | `Dealer(side=...)`, `MarketConfig.dealer_side` |
| Options | at-the-money straddles (a call and a put with one strike), strike = current price | prereg | `Dealer._roll` |
| Ladder | a new straddle every 15 steps, maturity 60 steps, closed 5 steps before expiry; 3–4 straddles in the book | prereg | `Dealer(issue_every=15, maturity=60, close_before=5)` |
| Pricing | Black–Scholes with a dividend yield; r = 5·10⁻⁴, q = current dividend / price | prereg | `options/black_scholes.py`, `Dealer._rates` |
| Volatility | standard deviation of the last 50 log returns, at least 0.003 per step | prereg | `options/volatility.py`, `Dealer(vol_window=50, vol_floor=0.003)` |
| Hedge | every step a market order up to the position −Δ of the book, size not limited | prereg | `Dealer.call` |
| Book size n₀ | 240 straddles in total (20 per dealer, 5 in each issue) | prereg rule: λ·\|Γ\| = 0.2, λ ≈ 0.0018, straddle gamma 0.459 at S = 100, T = 32.5, σ = 0.003 | `MarketConfig.dealer_book`, `experiments/config.py: N0` |
| Sizes for the sensitivity analysis | {0.25; 0.5; 1; 2; 4}·n₀ | prereg | `SIZE_FACTORS` |

#### 4.10.8 Run protocol

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Run length | 1500 steps | prereg | `STEPS` |
| Burn-in | 500 steps; statistics over steps 501–1500 | prereg | `BURN_IN` |
| Replications | 60 per configuration in the main tests, 30 per size in the sensitivity analysis | Amendment 1 | `N_REPS`, `N_REPS_SENSITIVITY` |
| Seeds | 1 000 000·configuration + 10 000·size + 100·J point + replication; debug runs +10 000 000 | prereg | `seed()` |
| J_ref | 0.0 | rule of Amendment 1 (the largest grid point left of the χ peak with χ at most half the maximum; there is none → 0) | `J_REF` |
| J_fix | 1.0 | prereg rule (the smallest grid point where mean \|m\| without dealers ≥ 0.8) | `J_FIX` |
| Failed runs | the grid point is excluded; with more than 3 failed points of 21 the replication is replaced | prereg | `MAX_FAILED_POINTS` |
| Hysteresis | 500 steps at J = 0, then J up and down the grid, 200 steps per level, the first 50 not used | prereg | `HYST_*` |

#### 4.10.9 Statistical analysis

| Parameter | Value | Source | Where in the code |
|---|---|---|---|
| Significance level | α = 0.05, Holm correction for three hypotheses | prereg | `ALPHA`, `analysis/stats_tests.holm` |
| Tests | Jonckheere–Terpstra (MH, A1), one-sided Mann–Whitney (A2) | prereg | `analysis/stats_tests.py` |
| Permutations | 10 000 | prereg | `N_PERM` |
| Bootstrap | 10 000 resamples, 95% CI | prereg | `N_BOOT`, `CI_LEVEL` |
| Secondary analysis of A1 | σ of non-overlapping 10-step returns | prereg, section 10 | `SIGMA_HORIZON` |

#### 4.10.10 Calibration data

| Parameter | Value | Source |
|---|---|---|
| Instrument, source, period | S&P 500 (^GSPC), Yahoo Finance, daily closing prices 2015–2024, 2515 returns | data |
| Target moments | mean ACF(\|r\|) at lags 1–20 = 0.285; excess kurtosis = 15.7 | data |
| Not in the criterion, reported for comparison | σ = 0.0113 per day; lag-1 autocorrelation of returns = −0.135 | data |
| Model step | a short intraday interval: the level of the model's σ (≈ 0.0014 per step) is below the daily one, so the calibration targets the shape of the distribution | prereg (team decision) |

## 5. Results and statistical analysis

### 5.1 Data and protocol

The model is frozen under the tag `config-v1`: a1 = 0.6, a2 = 30, v1 = 0.1 (Amendment 1 to the prereg),
market-maker parameters from the calibration (`mm_softlimit = 100`, `mm_min_quote = 1`), dealer book size
n₀ = 240 straddles, J_fix = 1.0, J_ref = 0.0. The values of n₀, J_fix and J_ref were computed by the
prereg rules, not chosen.

The main experiment has three configurations (short, none, long), 21 points of the J grid from 0 to 2 in
steps of 0.1, and 60 replications; each point of each replication is a separate simulation of 1500
steps, the first 500 of which are discarded as burn-in. The seed of each simulation is a function of the
configuration, the book size, the grid point and the replication number; the configurations have
disjoint seed streams. The sensitivity analysis adds four book sizes (60, 120, 480 and 960 straddles)
with 30 replications each; the hysteresis loops for auxiliary hypothesis A2 number 60 per configuration.
In total there are 11 340 sweep runs and 184 loops.

Failed runs (one side of the order book emptied) are rare: 1 of 3780 in the main experiment (long),
2 of 630 in the sensitivity analysis (short with 960 straddles), and 4 of 184 among the loops; they were
replaced by the next seeds according to the prereg rule. No replication had to be replaced as a whole,
so all samples are complete: 60 observations per configuration for each hypothesis. A peak of χ(J) at
the edge of the grid, where J_c is not refined by the parabola and is set to the edge value, occurred in
2, 1 and 1 of 60 replications (short, none, long).

Each hypothesis is tested on one statistic per run (the J_c of a replication, the σ of a run, the loop
area), not on time steps, so the observations are independent. The ordered hypotheses MH and A1 are
tested with the Jonckheere–Terpstra test (Jonckheere, 1954): it is non-parametric and sensitive
precisely to an ordered alternative, while the distributions of J_c and especially σ are skewed (the
skewness of J_c is 0.3–0.8 and that of σ reaches 4.8), which makes ANOVA inappropriate. The p-value is
a permutation p-value (10 000 permutations); the normal approximation with a tie correction is reported
for comparison. Hypothesis A2 compares two groups and is tested with a one-sided Mann–Whitney test. The
Holm correction (Holm, 1979) is applied to the three main tests at α = 0.05. Effect sizes come with 95%
percentile bootstrap intervals (10 000 resamples, each group resampled separately).

### 5.2 The mechanism in the full data

Before testing the hypotheses we checked that the dealers act on the market as intended. The hedge
follows the trend under short gamma and trades against it under long gamma: the median correlation of
the dealers' flow with the price change on the previous step is 0.097 and −0.109. Dealers account for
10.9% and 10.5% of the executed aggressive volume.

Dealers affect herding only through the price term in the chartist field. We measure its strength as
κ, the slope of the log return on the chartist magnetisation multiplied by a2/v1: the price term then
contains κ·m and acts as an addition to the global coupling. The Frey multiplier M = 1/(1 + λΓ_book)
(Frey & Stremme, 1997) is computed with λ = 0.0018, the price shift per lot given by the prereg rule (the
mean of (FVS(Q) − spread)/Q over Q = 10, 20 and 50 in the calibration runs), and the median gamma of the
dealers' book; at n₀ it is 1.17 for short and 0.87 for long. Over the whole J grid, short gamma
strengthens the channel by a factor of 1.10 [1.01; 1.26]: the prediction of 1.17 lies inside the interval,
although the point estimate is lower. Long gamma does not weaken the channel: 1.03 [0.91; 1.17] against a
prediction of 0.87, which lies outside the interval. At J = J_fix the order κ(short) > κ(none) > κ(long)
holds (0.175; 0.159; 0.138), but the intervals are wide: 1.10 [0.79; 1.39] and 0.86 [0.58; 1.28], both
covering the predictions.

Two remarks on λ and M. First, λ estimated on the full data with Q = 50 alone is lower (median 0.0011),
because the book is deeper away from the best quotes and the price shift per lot falls with Q; the prereg
rule applied to the full-data runs without dealers gives 0.0019–0.0020, close to the calibration value
(docs/results.md). With λ = 0.0011 the multipliers would be 1.10 and 0.92. Second, even with λ = 0.0018
the multiplier at n₀ is 1.17, not the 1.25 assumed in the power calculation. The prereg rule for n₀
(λ|Γ| = 0.2) uses the gamma of an at-the-money straddle, whereas the actual gamma of the ladder is lower:
straddles are issued at the current price and then drift away from the money. The median gamma of the
book at n₀ is 80.8 for 240 straddles, which gives λ|Γ| ≈ 0.15. This is a limitation of the design, not a
computational error: the book size was set by a rule fixed in advance.

Figure F3 shows these quantities across the J grid (3779 valid runs of 3780). The hedge has the intended direction at every value of
J (panel a), and the correlation is stronger above J ≈ 1, where the herd is almost fully ordered. Dealers
account for about 11% of the executed aggressive volume below J_fix and for 9–10% above it (panel c).
Panel b shows why the effect on herding is small: the price channel κ falls from about 0.5 at J = 0 to
about zero at J = 2 in all three configurations, and the three curves almost coincide.

![F3](figures/F3_mechanism.png)

**Figure F3.** The hedging mechanism in the main experiment (book n₀ = 240, 60 replications, failed runs left out). (a) Correlation of the dealers' signed market-order volume at step t with the price change from t − 1 to t. (b) Strength of the price channel κ = (a2/v1)·b, b the slope of the log return on the chartist magnetisation. (c) Dealers' share of the executed aggressive volume. Lines are medians over replications at each J, bands the interquartile range (in panel b for 'none' only); the dotted line marks J_fix = 1.0.

### 5.3 Main hypothesis (MH): the critical coupling

- **Quantity:** J_c = argmax_J χ(J), χ(J) = N_ch·Var_t(|m_t|), refined by the vertex of a parabola.
- **H₀:** the distributions of J_c in the three configurations are identical. **H₁:**
  J_c(short) ≤ J_c(none) ≤ J_c(long), with at least one inequality strict.
- **Test:** Jonckheere–Terpstra, one-sided, α = 0.05; 60 replications per configuration.
- **Result:** J = 5268, permutation p = 0.639 (normal approximation: z = −0.35, p = 0.636);
  Holm-adjusted p = 1.
- **Effect size:** med J_c(none) − med J_c(short) = 0.080 [−0.013; 0.180];
  med J_c(long) − med J_c(none) = −0.106 [−0.178; 0.049]; Kendall's τ between the configuration order
  and J_c = −0.020 [−0.130; 0.091].
- **Conclusion:** H₀ is not rejected. The data do not support the claim that the sign of the dealers'
  gamma shifts the critical coupling in the predicted order.

The χ(J) curves of the three configurations practically coincide (Fig. F4), as does the mean
magnetisation (Fig. F5): the short and long means lie within the spread of the replications without
dealers. The distributions of J_c (Fig. F6) are wide: the standard deviation is 0.21–0.28 with medians
of 0.38–0.49. Short gamma shifts the median J_c down, in the direction of the hypothesis, by 0.08, but
the interval covers zero. Contrary to the hypothesis, long gamma also shifts the median down, by 0.11,
and this interval covers zero as well. This agrees with the mechanism: long gamma does not weaken the
price channel, so it has no means of raising J_c. Re-running the test without the replications whose
peak lies at the edge of the grid (exploratory, 58/59/59 observations) gives the same conclusion:
p = 0.693.

![F4](figures/F4_chi.png)

**Figure F4.** Susceptibility χ(J) = N_ch·Var(|m|) in the main experiment (book n₀ = 240 straddles, 60 replications per configuration): lines are means over replications, the grey band is the 10–90% quantile range over the replications without dealers (none). short: short dealer gamma; none: empty book; long: long gamma.

![F5](figures/F5_m.png)

**Figure F5.** Mean |m| after burn-in as a function of J, main experiment; lines are means over 60 replications, the grey band is the 10–90% quantile range without dealers (none).

![F6](figures/F6_jc.png)

**Figure F6.** J_c of every replication (argmax χ(J) refined by a parabola), main experiment, 60 replications per configuration; the box shows the median and quartiles; hollow markers are peaks at the edge of the grid (J_c set to the edge).

### 5.4 Auxiliary hypothesis A1: volatility

- **Quantity:** σ, the standard deviation of per-step log returns over steps 501–1500 at J = J_fix = 1.0.
- **H₀:** the distributions of σ are identical. **H₁:** σ(long) ≤ σ(none) ≤ σ(short), with at least one
  inequality strict.
- **Test:** Jonckheere–Terpstra, one-sided, α = 0.05; 60 runs per configuration.
- **Result:** J = 5767, permutation p = 0.166 (z = 0.96); Holm-adjusted p = 0.498.
- **Effect size:** med σ(short)/med σ(none) = 1.19 [0.94; 1.44]; med σ(none)/med σ(long) = 0.97 [0.85; 1.19].
- **Conclusion:** H₀ is not rejected.

Short gamma raises median volatility by 19%, of the same order as the Frey multiplier predicts, but the
interval covers one; long gamma does not lower volatility (Fig. F7, left). The pre-registered secondary
analysis of σ of non-overlapping 10-step returns (outside the Holm family) shows the same direction more
strongly: σ(short)/σ(none) = 1.36 [0.86; 2.11], σ(none)/σ(long) = 1.05 [0.64; 1.56], p = 0.093
(Fig. F7, right). One-step returns at J_fix mostly reflect price jumps between the best quotes; over a
horizon of several steps this noise averages out. Sampling returns at a coarser frequency is the simple
remedy for such microstructure noise in realised volatility when the noise is not modelled explicitly
(Aït-Sahalia, Mykland & Zhang, 2005).

![F7](figures/F7_sigma.png)

**Figure F7.** σ of log returns at J_fix = 1.0, main experiment, 60 runs per configuration: left, one-step returns (hypothesis A1); right, non-overlapping 10-step returns (secondary analysis, prereg section 10); log scale.

### 5.5 Auxiliary hypothesis A2: hysteresis

- **Quantity:** the loop area A = Σ_J |m↑(J) − m↓(J)|·ΔJ in one long run: J sweeps the grid up and
  down, 200 steps per level, the first 50 of which are discarded.
- **H₀:** the distributions of A in the short and none configurations are identical. **H₁:** A(short) is
  stochastically larger than A(none).
- **Test:** Mann–Whitney, one-sided, α = 0.05; 60 loops per configuration.
- **Result:** U = 1777, exact p = 0.549; Holm-adjusted p = 1.
- **Effect size:** probability of superiority = U/(n₁n₂) = 0.494 [0.388; 0.599];
  med A(short) − med A(none) = −0.0003 [−0.023; 0.022].
- **Conclusion:** H₀ is not rejected.

The loops of all three configurations are almost closed (Fig. F8), and the median areas coincide
(0.225; 0.225; 0.220). At this book size there is no discontinuous transition of the kind that nonlinear
hedging demand could produce (Gennotte & Leland, 1990). The non-zero area arises mainly from noise: the
absolute value in the definition of A makes it positive even without hysteresis.

![F8](figures/F8_hysteresis.png)

**Figure F8.** Hysteresis loops: mean |m| per level with J increasing (solid line) and decreasing (dashed), averaged over 60 loops per configuration; 200 steps per level, the first 50 discarded; the shading is the loop area. Descriptive for long (hypothesis A2 compares short with none).

### 5.6 Summary and the Holm correction

| Hypothesis | Test | Statistic | p | Holm-adjusted p | Decision at α = 0.05 |
|---|---|---|---|---|---|
| MH: J_c(short) ≤ J_c(none) ≤ J_c(long) | Jonckheere–Terpstra | J = 5268 | 0.639 | 1 | H₀ not rejected |
| A1: σ(long) ≤ σ(none) ≤ σ(short) | Jonckheere–Terpstra | J = 5767 | 0.166 | 0.498 | H₀ not rejected |
| A2: A(short) > A(none) | Mann–Whitney | U = 1777 | 0.549 | 1 | H₀ not rejected |

Holm correction: the smallest p (0.166) is multiplied by 3, the next (0.549) by 2 and the last (0.639)
by 1; the adjusted values are made non-decreasing and capped at one. No hypothesis is rejected, with or
without the correction.

### 5.7 Test assumptions

Independence of the observations holds by construction: each observation is a separate simulation with
its own seed, and the configurations have disjoint seed streams. The scale is ordinal. The tests compare
a shift of distributions correctly if their shapes are similar. The spread within groups is comparable:
the Fligner–Killeen test does not reject equality of spread for J_c (p = 0.378), σ (p = 0.152) or the
loop area (p = 0.430). The shapes of σ differ in skewness (1.2 for short against 4.8 and 4.2 for none
and long, where a few runs have very high volatility), so the result for A1 should be read as a test of
stochastic ordering, not of a shift in medians. We phrase the conclusions accordingly.

### 5.8 Sensitivity analysis: book size

The sensitivity analysis (Fig. F9) is not part of the Holm family. For each of the five book sizes we
compare the medians of J_c with 30 replications per configuration:

| Book | Frey M (short) | ΔJ_c = med short − med none | 95% CI | p (Jonckheere–Terpstra) | Failed runs |
|---|---|---|---|---|---|
| 0.25·n₀ = 60 | 1.04 | −0.025 | [−0.138; 0.082] | 0.069 | 0 |
| 0.5·n₀ = 120 | 1.08 | +0.014 | [−0.121; 0.196] | 0.422 | 0 |
| 1·n₀ = 240 | 1.17 | −0.087 | [−0.184; 0.096] | 0.916 | 1 |
| 2·n₀ = 480 | 1.38 | −0.017 | [−0.212; 0.163] | 0.465 | 0 |
| 4·n₀ = 960 | 1.94 | −0.101 | [−0.234; 0.024] | 0.072 | 2 |

The largest shift in the direction of the hypothesis occurs with the largest book: −0.10, p = 0.072,
where the Frey multiplier reaches 1.94. The estimated shift does not grow consistently across the five
sizes. An unadjusted p-value near 0.07 also appears at the smallest book, where the multiplier is 1.04.
The intervals include zero throughout. The per-size comparisons are exploratory, and the p-values are
unadjusted across sizes. The table shows the number of failed runs at each book size.

![F9](figures/F9_sensitivity.png)

**Figure F9.** Sensitivity analysis: ΔJ_c = med J_c(short) − med J_c(none) with a 95% bootstrap CI for five sizes of the dealers' book (30 replications per configuration and size); below the axis, the book size in straddles and the Frey multiplier M = 1/(1 + λΓ_book) for short with λ = 0.0018 (prereg rule). Negative values are in the direction of the main hypothesis (MH).

### 5.9 Frey prediction against observed volatility

Figure F10 uses `results/summary/sweep.csv` (11 340 runs, model `783cf8ded8`) and the frozen
`experiments/config.py::LAMBDA = 0.0018012766666666812`, displayed as **0.0018**. We do not refit λ
to the observed volatility. At each of the five book sizes we take the first **30 valid runs per
configuration at J_fix=1.0**, including the first 30 at n₀, as required for sensitivity analysis by
Amendment 1. This gives 450 selected runs for short, none and long. None of the three failed runs
in the full sweep occurred at J_fix; all three remain in the failure audit.

The observed quantity is a **ratio of medians**, `R = median(σ_side)/median(σ_none)`, using the one-step
σ column. Its pointwise 95% percentile bootstrap interval uses 10 000 resamples of the runs in each
configuration independently. Equal replication numbers across configurations do not create pairs:
their seed streams are disjoint. We do not resample time steps or treat the 999 returns within a run
as independent observations.

For the prediction we use `M = 1/(1 + λ·median(dealer_gamma))`. The gamma column is the signed total
gamma of all 12 dealers, already averaged within a run. We take its median over the **same selected
J_fix runs** used for the corresponding σ numerator. This is a summary-level plug-in approximation,
not an average of the per-step multipliers, which cannot be recovered from this column. The bootstrap
intervals describe uncertainty in R conditional on the fitted model; they do not propagate uncertainty
in λ or the plug-in gamma and are not simultaneous intervals over the five sizes.

![F10](figures/F10_frey.png)

**Figure F10.** Local Frey comparison at J_fix = 1.0: observed ratios of median one-step σ to none with pointwise 95% percentile bootstrap intervals (10 000 independent resamples over runs), and M = 1/(1 + λ·median Γ_book). The first 30 valid runs per configuration and size are used, including at n₀. Gamma is the signed dealer_gamma from these same runs, already averaged within each run. λ = 0.0018 is fixed from experiments/config.py; its uncertainty and that of gamma are not in the intervals. Exploratory, outside the Holm family.

| Book / n₀ | Straddles | Frey M, short | Observed short / none [95% CI] | Frey M, long | Observed long / none [95% CI] |
|---|---:|---:|---|---:|---|
| 0.25 | 60 | 1.043 | 1.332 [0.841; 1.622] | 0.961 | 1.122 [0.714; 1.564] |
| 0.5 | 120 | 1.089 | 0.991 [0.835; 1.258] | 0.923 | 0.893 [0.747; 1.220] |
| 1 | 240 | 1.162 | 1.180 [0.924; 1.703] | 0.860 | 1.045 [0.850; 1.222] |
| 2 | 480 | 1.446 | 0.752 [0.638; 0.988] | 0.761 | 0.901 [0.691; 1.163] |
| 4 | 960 | 2.015 | 1.562 [1.163; 2.141] | 0.599 | 1.040 [0.811; 1.296] |

**Sensitivity to the control sample.** F10 uses 30 separate control runs at each size.
With empty books the control mechanism is identical across sizes. As a post hoc check we keep
each group of 30 dealer runs and pool the 150 controls. We independently resample runs within
each dealer group and the common pool, using the same resampled denominator across comparisons.
The table reports median ratios and pointwise 95% percentile intervals from 10,000 draws
(seed 20261213, run `python -m frey.sensitivity`).

| Straddles | Short / pooled none | Long / pooled none |
|---|---|---|
| 60 | 1.149 [0.965, 1.350] | 0.968 [0.841, 1.295] |
| 120 | 0.991 [0.891, 1.207] | 0.893 [0.792, 1.149] |
| 240 | 1.048 [0.845, 1.522] | 0.928 [0.769, 1.105] |
| 480 | 0.830 [0.757, 1.034] | 0.994 [0.815, 1.217] |
| 960 | 1.668 [1.258, 2.217] | 1.111 [0.885, 1.347] |

**Conclusion.** At 240 straddles the original short ratio of 1.180 is close to M = 1.162.
Pooling moves it to 1.048. Both intervals include one. At 480 straddles the model predicts
1.446, while the original estimate is 0.752 [0.638, 0.988]. With pooled controls the estimate
is 0.830 [0.757, 1.034]. The evidence for a reduction therefore depends on the control sample.
At 960 straddles both short intervals lie above one. Every long interval includes one under
both specifications. The short response is non-monotone across sizes.

The local formula assumes that all hedge adjustments occur within the same price move.
Dealers in the simulation respond to past moves. Feedback can accumulate over successive steps,
so M may better describe a cumulative response over several steps. A one-step volatility ratio
alone cannot establish that longer-horizon prediction.

F10 is exploratory (prereg section 6), outside the MH/A1/A2 Holm family. The intervals above are
descriptive pointwise comparisons, not new corrected hypothesis tests or a formal goodness-of-fit test
for the Frey model. A fixed price-impact coefficient, within-run averaging of gamma, and endogenous
changes in the order book are possible limitations of the approximation; this comparison does not
identify which of them causes the discrepancies. No denominator based on a selected run's mean gamma
is nonpositive, but summary data alone cannot rule out brief per-step instabilities.

Two differences from other report figures are intentional. F9 uses gamma pooled over the full J grid,
so its short-gamma multipliers (about 1.17 at n₀ and 1.94 at 4n₀) differ from F10's matched-J_fix values
(1.16 and 2.02). The main A1 test uses 60 runs per group at n₀ and gives a ratio of 1.192
[0.935; 1.436], whereas F10 uses 30 at every size and gives 1.180 [0.924; 1.703]. These are different
samples, not changes to λ or the registered hypothesis.

Reproduce with `python -m frey.summary`. The figure is `report/figures/F10_frey.png`; the numerical
table is `results/summary/frey.csv`, the selected rows are `frey_runs.csv`, and all failed full-sweep
rows are `frey_failed_runs.csv`. `frey_manifest.json` records the input SHA-256, exact λ, sample rule,
bootstrap seed, resample count and software versions. The existing journal-based `frey/compare.py`
remains a separate per-step diagnostic and is not the generator of this F10.

### 5.10 Summary of results

None of the three pre-registered hypotheses is supported. The mechanism, however, is visible along the
whole chain. The hedge trades in the right direction. Short gamma strengthens the price channel by a
factor of 1.10, consistent with the Frey multiplier of 1.17, raises volatility by 19% and shifts J_c down
by 0.08, all in the
direction of the hypotheses but within the spread between replications. Long gamma does not act
symmetrically: its price channel, volatility and J_c do not differ from the market without dealers. A
10% change in the price channel is too small to detect a shift of the transition with 60 replications:
the spread of J_c across replications (SD 0.21–0.28) is several times larger, and the minimum detectable
shift in medians (0.124) exceeds the observed one (0.080). The effect is small because the dealers
strengthen the price channel by only about 10%: the Frey multiplier for a book of n₀ is 1.17 instead of
the 1.25 built into the design, and the measured amplification is lower still.

## 6. Conclusions

**Answer to the research question.** In our model the sign of the dealers' gamma does not shift the
critical coupling of the herding transition by a detectable amount. At α = 0.05, we do not reject any of the three null hypotheses. The unadjusted p-values are 0.639 for
the ordered shift in J_c (MH), 0.166 for the ordered shift in volatility at J_fix (A1), and 0.549 for
larger hysteresis loops under short gamma (A2). The corresponding Holm-adjusted p-values are 1.000,
0.498 and 1.000.

**The mechanism works, but weakly.** The diagnostics show two links in the proposed mechanism. The hedge
trades with the trend under short gamma and against it under long gamma (F3), and dealers account for about
11% of the executed aggressive volume. Short gamma strengthens the price channel of the chartist field by a
factor of 1.10 [1.01; 1.26], consistent with the Frey multiplier of 1.17 of the actual book; it raises
median volatility by 19% (ratio 1.19 [0.94; 1.44]; over 10-step returns 1.36 [0.86; 2.11]) and lowers the
median J_c by 0.08 [−0.01; 0.18]. All these effects point in the predicted direction, but only the first
excludes no effect. Long gamma does not mirror short gamma: the price channel is not weakened (1.03
[0.91; 1.17] against a predicted 0.87), and the volatility and J_c intervals include no change relative to the market without dealers. The experiment leaves the source of this asymmetry open.
The local Frey multiplier provides a benchmark for the base book (F10, Section 5.9). At J_fix and
240 straddles, the short-gamma prediction of 1.162 is close to the observed ratio of 1.180 using
the original control. Both the original and pooled intervals at that size include one. At 480
straddles, the original ratio is 0.752 [0.638, 0.988]. With the common pool of 150 controls, the
ratio is 0.830 [0.757, 1.034], so the evidence of a reduction depends on the control sample. At
960 straddles both short-gamma intervals lie above one. Every long-gamma interval includes one.
The benchmark assumes immediate feedback. In the simulation dealers act in random order during
each step, so the response to a price move can extend over several steps. A comparison over
several return horizons would help assess the role of this delay.

**Why the effect is not detected.** The dealers change the price channel by about 10%, while J_c varies
across replications with a standard deviation of 0.21–0.28. With 60 replications, a one-sided test of the
difference in median J_c at α = 0.05 detects a shift of 0.124 with 80% power, above the observed 0.080; a
simulation of the Jonckheere–Terpstra test at the Holm level, with only short gamma shifting J_c, gives a
similar value. These are post hoc calculations. Detecting a shift of 0.080 would take about
60·(0.124/0.080)² ≈ 145 replications per configuration. The effect is also smaller than
designed: the book size was fixed by the Frey rule for at-the-money straddles, but the ladder drifts away
from the money, so the multiplier is 1.17 instead of 1.25. Larger books do not change the picture: across
five sizes there is no consistent growth of the shift, and even at 4·n₀ (M = 1.94) the shift of −0.10 has
p = 0.072 in an exploratory, uncorrected test. The correct wording is therefore "not detected": a small
effect of short gamma is not excluded.

**What this means for real markets.** In our market, short-gamma hedging by dealers with about 11% of the
turnover strengthens the reaction of prices to herding and tends to raise volatility, in line with the
empirical link between hedging demand and intraday momentum (Baltussen et al., 2021), but it does not by
itself push the market into herding at a weaker interaction between traders. For that, hedging would have
to be a much larger part of the order flow, or traders much more sensitive to the price trend than in our
calibration.

**Limitations.** (1) *Scale of the model* (Section 4.5): the volatility per step is about 0.0014 against
0.0113 per day in the data, 52% of the steps have a zero return, the lag-1 autocorrelation of returns is
+0.36 against −0.14, and the excess kurtosis is unstable across runs; the calibration matches the shape of
returns, not their level. (2) *Strength of the price channel* (Section 3): the conclusions hold for
a2 = 30, the strengthened reaction of chartists to the price trend adopted in Amendment 1; with a2 = 1 the
dealers' channel is practically absent. (3) *Power and measures* (Section 5): the main test has less power
than designed, the hysteresis area with an absolute value is biased upwards by noise, and the sensitivity
analysis is exploratory. (4) *Dealers* (Section 4.4): they price options by Black–Scholes with a historical
volatility that sits at its floor of 0.003 in most steps, the option counterparties are outside the model,
the hedge is rebalanced in every step without a no-trade band, each closed straddle unwinds its hedge in a
single market order (about a third of the dealers' volume), new straddles start with a small non-zero
delta, and the populations of the trader types are fixed; with a single asset, there is no cross-market
hedging. (5) *Market mechanics* (Section 4.3): no time priority at equal prices, filled orders among the
candidates for cancellation, rounding of the mid-price and no budget constraints; they are
the same in all configurations, but they add noise to one-step price changes.

**Further work.** The analysis above suggests four extensions: about 145 replications per configuration
to test a shift of the size we observed; a model of the microstructure noise in the volatility estimate
instead of coarser sampling; a calibration of the chartists' reaction to the trend on intraday data; and a
study of the asymmetry between short and long gamma, for example with hedging bands or with dealers who
hedge only part of their delta.

## 7. References

- Aït-Sahalia, Y., Mykland, P. A., & Zhang, L. (2005). How often to sample a continuous-time process in the presence of market microstructure noise. *Review of Financial Studies*, 18(2), 351–416. doi:10.1093/rfs/hhi016
- Baltussen, G., Da, Z., Lammers, S., & Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics*, 142(1), 377–403. doi:10.1016/j.jfineco.2021.04.029
- Chiarella, C., Iori, G., & Perelló, J. (2009). The impact of heterogeneous trading rules on the limit order book and order flows. *Journal of Economic Dynamics and Control*, 33(3), 525–537. doi:10.1016/j.jedc.2008.08.001
- Cont, R. (2001). Empirical properties of asset returns: stylized facts and statistical issues. *Quantitative Finance*, 1(2), 223–236. doi:10.1080/713665670
- Cont, R., & Bouchaud, J.-P. (2000). Herd behavior and aggregate fluctuations in financial markets. *Macroeconomic Dynamics*, 4(2), 170–196. doi:10.1017/S1365100500015029
- Franke, R., & Westerhoff, F. (2012). Structural stochastic volatility in asset pricing dynamics: Estimation and model contest. *Journal of Economic Dynamics and Control*, 36(8), 1193–1211. doi:10.1016/j.jedc.2011.10.004
- Frey, R. (1998). Perfect option hedging for a large trader. *Finance and Stochastics*, 2(2), 115–141. doi:10.1007/s007800050035
- Frey, R., & Stremme, A. (1997). Market volatility and feedback effects from dynamic hedging. *Mathematical Finance*, 7(4), 351–374. doi:10.1111/1467-9965.00036
- Gennotte, G., & Leland, H. (1990). Market liquidity, hedging, and crashes. *American Economic Review*, 80(5), 999–1021.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
- Jonckheere, A. R. (1954). A distribution-free k-sample test against ordered alternatives. *Biometrika*, 41(1–2), 133–145. doi:10.1093/biomet/41.1-2.133
- Lux, T., & Marchesi, M. (1999). Scaling and criticality in a stochastic multi-agent model of a financial market. *Nature*, 397(6719), 498–500. doi:10.1038/17290
- Ni, S. X., Pearson, N. D., Poteshman, A. M., & White, J. (2021). Does option trading have a pervasive impact on underlying stock prices? *Review of Financial Studies*, 34(4), 1952–1986. doi:10.1093/rfs/hhaa082
- Samanidou, E., Zschischang, E., Stauffer, D., & Lux, T. (2007). Agent-based models of financial markets. *Reports on Progress in Physics*, 70(3), 409–450. doi:10.1088/0034-4885/70/3/R03

## Appendix A. Figures, scripts and reproduction

Every figure is rebuilt from files in the repository. F4–F9 come from one command,
`python analysis/make_figures.py`, and a repeated build produces byte-identical files; F3 and F10 are also
byte-identical on a rebuild. The captions of F4–F10 are also in `report/figures/captions.md`.

| Figure | What it shows | Code | Data |
|---|---|---|---|
| F1 | ACF of absolute returns, S&P 500 against the model | `calibration/report.py` (`python -m calibration.report`) | `results/calibration_v2/`, `data/raw/gspc_2015_2024.csv` |
| F2 | distribution of returns, raw and standardised | `calibration/report.py` | `results/calibration_v2/`, `data/raw/gspc_2015_2024.csv` |
| F3 | hedge direction, price channel κ, dealers' share by J | `scripts/make_f3.py` | `results/summary/sweep.csv` |
| F4 | χ(J) by configuration, main experiment | `analysis/make_figures.py`, `plot_curves` | `results/summary/sweep.csv` |
| F5 | mean \|m\| after burn-in as a function of J | `analysis/make_figures.py`, `plot_curves` | `results/summary/sweep.csv` |
| F6 | J_c of each replication by configuration | `analysis/make_figures.py`, `plot_jc` | `results/summary/sweep.csv` |
| F7 | σ at J_fix: per step (A1) and per 10 steps (secondary analysis) | `analysis/make_figures.py`, `plot_samples` | `results/summary/sweep.csv` |
| F8 | hysteresis loops by configuration | `analysis/make_figures.py`, `plot_hysteresis_panels` | `results/summary/hysteresis.csv` |
| F9 | ΔJ_c by book size with the Frey multiplier | `analysis/make_figures.py`, `plot_sensitivity` | `results/summary/sweep.csv` |
| F10 | Frey prediction against observed volatility ratios | `frey/summary.py` (`python -m frey.summary`) | `results/summary/sweep.csv` |

Reproducing all numbers and figures (from the repository root, environment from `requirements.txt`):

```bash
python experiments/run_sweep.py --scale main          # main experiment
python experiments/run_hysteresis.py --scale main     # hysteresis loops
python experiments/run_sweep.py --scale sensitivity   # four more book sizes
python analysis/run_analysis.py                       # docs/results.md, tables
python analysis/make_figures.py                       # F4-F9, captions.md
python scripts/make_f3.py                             # F3
python -m frey.summary                                # F10 and its run summary
python -m frey.sensitivity                            # pooled-control F10 table
# Restore the calibration archive in a clean checkout before rebuilding F1/F2.
python -m calibration.report                          # F1, F2
python scripts/build_report_tex.py                    # report/report.tex
cd report && tectonic report.tex                      # report/report.pdf
```

The calibration archive and restoration instructions are in `data/calibration/`. To rerun the calibration
simulations, follow the stages in `docs/calibration.md`. Record the environment alongside the fixed
seeds when checking reproduction. On 18 cores the full computation took about 45 minutes.


## Appendix B. Editorial and presentation support

ChatGPT was used during final preparation to review wording and consistency in the report, assemble
the defence slides, and draft the timed speaking notes. The reported estimates are taken from the saved
experiment summaries. This preparation did not change the simulation model, the experiment protocol,
or the statistical tests.
