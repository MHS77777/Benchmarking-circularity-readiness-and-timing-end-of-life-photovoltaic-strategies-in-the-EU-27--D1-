# Colab verification of the Revision 1 analyses

Date: 15 December 2026. The author ran `Revision1_Colab.ipynb` on Google Colab and returned `rev1_results_colab.zip`.
Compared with the reference run made in the cloud workspace (same code, same plan hash).

- Files compared: 39 of 39 (same file names in both runs).
- Byte-identical: 28 files, including all four summary files' text reports `RESULTS_R1.md` and `CLAIMS_R1.md`, and three of the four summary JSONs.
- The other 11 files differ only at floating-point rounding: largest relative difference 7e-10 (in the stored Monte Carlo draws); largest in a summary file 2e-13.
- Values compared: 1,973,479. None differs by more than rounding.

The two runs used different machines and library builds, which is the usual source of differences at this size.
