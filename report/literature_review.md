# Literature review

Joint literature review of the report (task B-11), 14 sources grouped by theme. The paragraphs on Lux and Marchesi (1999), Cont and Bouchaud (2000), Chiarella, Iori and Perelló (2009), Samanidou et al. (2007) and the closing paragraph are by A ([literature_A.md](literature_A.md)); those on Gennotte and Leland (1990), Baltussen et al. (2021), Jonckheere (1954), Holm (1979) and Aït-Sahalia et al. (2005) are by C ([literature_C.md](literature_C.md)); those on Cont (2001), Franke and Westerhoff (2012), Frey and Stremme (1997), Frey (1998) and Ni et al. (2021) expand the empirical motivation of B ([sections_B.md](sections_B.md)) into the same format. For each source: what it does, its method, its result and how it relates to our question. Bibliographic data were checked against Crossref and OpenAlex; the descriptions follow the published abstracts, except for Lux and Marchesi (1999), which has no indexed abstract. Numbers from our own work come from [docs/results.md](../docs/results.md), [docs/calibration.md](../docs/calibration.md) and the report sections. BibTeX: [references.bib](references.bib).

## 1. Stylized facts and herding in agent-based markets

Our model belongs to the agent-based literature that explains the statistical regularities of returns by interaction among traders. We start from the facts such a model has to reproduce and then turn to the herding models our chartists come from.

### Cont (2001): stylized facts of asset returns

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

### Lux and Marchesi (1999): interacting traders and scaling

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

### Cont and Bouchaud (2000): herding and heavy tails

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

### Samanidou, Zschischang, Stauffer and Lux (2007): a review of agent-based models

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

## 2. Order-driven markets and the estimation of agent-based models

Two further choices shape our market: prices are formed in a limit order book, and the free parameters are calibrated by matching simulated moments to data.

### Chiarella, Iori and Perelló (2009): heterogeneous trading rules in a limit order book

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

### Franke and Westerhoff (2012): estimating a herding model by simulated moments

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

## 3. Feedback from dynamic hedging

The second line of research concerns traders whose orders are dictated by an option position. Theory predicts how their hedging changes volatility and can cause discontinuous price moves; empirical work finds traces of this channel in real markets.

### Frey and Stremme (1997): volatility under dynamic hedging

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

### Frey (1998): option hedging by a large trader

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

### Gennotte and Leland (1990): hedging and crashes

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

### Ni, Pearson, Poteshman and White (2021): hedging and stock volatility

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

### Baltussen, Da, Lammers and Martens (2021): hedging demand and intraday momentum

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

## 4. Statistical methods

Three methodological sources fix how the pre-registered hypotheses are tested and how volatility is measured in the presence of microstructure noise.

### Jonckheere (1954): a test against ordered alternatives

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

### Holm (1979): a sequentially rejective multiple test procedure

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

### Aït-Sahalia, Mykland and Zhang (2005): sampling frequency and microstructure noise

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

## 5. Where our project stands

The models above explain fat tails and volatility clustering by interaction among traders, but none of them
contains traders whose orders are dictated by an option position. The literature on dynamic hedging (Frey
and Stremme, 1997; Gennotte and Leland, 1990; Baltussen et al., 2021) studies exactly such traders, but
without herding among the other participants. Our project connects the two lines: it puts delta-hedging
option dealers into a herding model with a limit order book and asks whether the sign of their gamma moves
the critical coupling of the herding transition.

## References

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
