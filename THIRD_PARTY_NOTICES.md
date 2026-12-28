# Methods and data

The manuscript bibliography provides the full references. The comparison
includes simple random sampling (Castro, Gómez and Tejada, 2009), the
Latin-square approach (Yang et al., 2024), KernelSHAP (Lundberg and Lee, 2017),
unbiased KernelSHAP (Covert and Lee, 2021), truncated Monte Carlo Shapley
(Ghorbani and Zou, 2019), and ShaplEIG (Rundel et al., 2026).

The supplied ShaplEIG module is an independent SciPy/MAP adapter. Its presence
does not imply that the official ShaplEIG software was used for these results.
The later Unbiased-KS uncertainty module implements the sampling covariance
for the complementary-pair estimator used in the archived experiments.

Application inputs originate from WDBC (Wolberg, Mangasarian and Street,
1993), MNIST (LeCun et al., 1998), and Ames housing (De Cock, 2011). The package
includes the processed inputs needed for the fixed experiments. Dataset and
method references are also retained in `simulations/data/definitions/` where recorded.

Python dependencies are separate third-party packages with their respective
licenses. No new license is assigned to the research source by the packaging
utilities.
