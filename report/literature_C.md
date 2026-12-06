# Literature review paragraphs by member C (task C-13)

Paragraphs for the joint literature review (task B-11). For each source: what it does, its method, its
result and how it relates to our question. Bibliographic data were checked against OpenAlex and Crossref;
the descriptions follow the published abstracts where these are available. Numbers from our own results
come from [docs/results.md](../docs/results.md). BibTeX entries: `report/references_C.bib`.

## Gennotte and Leland (1990): hedging and crashes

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

## Baltussen, Da, Lammers and Martens (2021): hedging demand and intraday momentum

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

## Jonckheere (1954): a test against ordered alternatives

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

## Holm (1979): a sequentially rejective multiple test procedure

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

## Aït-Sahalia, Mykland and Zhang (2005): sampling frequency and microstructure noise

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

## References

- Aït-Sahalia, Y., Mykland, P. A., & Zhang, L. (2005). How often to sample a continuous-time process in
  the presence of market microstructure noise. *Review of Financial Studies*, 18(2), 351–416.
  doi:10.1093/rfs/hhi016
- Baltussen, G., Da, Z., Lammers, S., & Martens, M. (2021). Hedging demand and market intraday momentum.
  *Journal of Financial Economics*, 142(1), 377–403. doi:10.1016/j.jfineco.2021.04.029
- Gennotte, G., & Leland, H. (1990). Market liquidity, hedging, and crashes. *American Economic Review*,
  80(5), 999–1021.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of
  Statistics*, 6(2), 65–70.
- Jonckheere, A. R. (1954). A distribution-free k-sample test against ordered alternatives.
  *Biometrika*, 41(1–2), 133–145. doi:10.1093/biomet/41.1-2.133
