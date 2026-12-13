# Defence script
## Option hedging as a hidden coupling

Target 6:40, with 20 seconds in reserve. The times are rehearsal marks measured from the first line. Figure labels and section headings are cues for the speakers.

### Alexandra Doroshenko · Part A · 0:00–2:10

**Slide 1 · 0:00 · Research question**

When an option dealer hedges, its trade can move the price that triggered the hedge. We ask whether this feedback changes how strongly traders have to imitate each other before the market starts to herd.

**Slide 2 · 0:22 · A market with 112 agents**

Our model has 112 agents trading in a continuous double auction. Market orders execute against resting quotes. The order book determines the price response. Thirty-five chartists sit on a ring. They respond to the price trend and to their neighbours. We vary the strength of that local interaction, J, and look for the transition to collective behaviour.

**Slide 3 · 0:56 · Three dealer configurations**

Twelve dealers hold ladders of straddles. They value them with Black–Scholes and hedge the book delta with market orders. As the price rises, short-gamma dealers buy and long-gamma dealers sell. Dealers with empty books provide the control. This gives us a channel through which hedging can influence chartists indirectly, through prices.

**Slide 4 · 1:31 · Figure F3**

Figure three checks that channel. The hedge flow follows the previous price move under short gamma and opposes it under long gamma. Dealers account for about eleven percent of aggressive executed volume. Under short gamma the estimated price channel is about ten percent stronger than in the control. We now need to see whether that is enough to move the transition. Semen will explain the calibration.

### Semen Burlakov · Part B · 2:10–4:12

**Slide 5 · 2:10 · Calibration and Figure F1**

We calibrated two market-maker settings to daily S&P 500 returns from 2015 through 2024. The targets were volatility clustering and excess kurtosis. On thirty fresh seeds, the calibration loss fell by about eighty-seven percent. The improvement came mainly from heavier tails. Volatility clustering remained weaker than in the index, and the tail target was sensitive to March 2020.

**Slide 6 · 2:51 · Why 240 straddles?**

For the book size we used the local feedback model of Frey. It combines gamma with the price impact of a trade. We estimated impact from the cost of walking the book and set a short-gamma design multiplier of one point two five. At the money this gives about two hundred and forty straddles, or twenty per dealer.

**Slide 7 · 3:29 · Figure F10**

At 240 straddles, the short-gamma prediction was one point one six. The observed one-step volatility ratio was close under the original control, with a wide interval. At 480, pooling the controls moves the interval across one, so the evidence of a reduction depends on the control sample. At 960, both intervals stay above one. The benchmark assumes immediate feedback. In our simulation it can take several steps. Gleb will present the formal tests.

### Gleb Nazarov · Part C · 4:12–6:40

**Slide 8 · 4:12 · Experimental design**

We used sixty independent replications per configuration in the main tests. Within each replication we varied J and located the peak in the fluctuations of absolute chartist sentiment. This gave one estimate of the critical coupling per replication. We also tested volatility at a fixed J and the area of the hysteresis loop.

**Slide 9 · 4:42 · Main hypothesis**

The short-gamma estimate of critical coupling was lower than the control by about zero point zero eight. The confidence interval includes zero, and the three groups do not follow the predicted ordering. The one-sided Jonckheere–Terpstra test gave a p-value of zero point six four.

**Slide 10 · 5:10 · Volatility and hysteresis**

Short-gamma median volatility was nineteen percent higher than the control. The interval includes equal volatility. The hysteresis areas were nearly the same. After the Holm correction, none of the three pre-registered tests reached the five percent threshold.

**Slide 11 · 5:33 · Sensitivity to book size**

Across five book sizes, the critical-coupling effect showed no consistent increase. A post hoc power calculation put the detectable median shift at about zero point one two, above the observed zero point zero eight. That comparison helps explain why the experiment could miss a small effect.

**Slide 12 · 6:00 · Conclusion**

In this model, hedging changes the price signal that chartists see. We could detect that link under short gamma. We could not establish a shift in the herding threshold. The next step is to increase the number of replications and check whether the volatility comparison changes when returns are measured over several steps. Thank you.
