## 快速选型建议（每类给你 2–3 个“即插即用”首选）

* **LAMOST/TAP**：China-VO TAP（官方）＋ `pyvo/astroquery`。([National Astronomy Data Center][1])
* **测光**：Lightkurve（TESS/Kepler）+ astroquery.gaia（DR3 Epoch）+ ztfquery（ZTF）+ ASAS-SN `skypatrol` + AAVSO VSP。([Lightkurve][4])
* **模板/参数**：iSpec（预处理+初值）→ Starfish/The Payne（精细/多标签）；批处理可辅以 rvspecfit。([GitHub][9])
* **光变频率**：Period04（主）+ Astropy（LS/BLS）+ VARTOOLS（批处理）。([period04.net][14])
* **RV/轨道**：SAPHIRES（TODCOR/BF/CCF）+ PyAstronomy（CCF/KeplerRV）+ rvfit（Kepler 拟合）+ PHOEBE/ellc（LC+RV 联合）。([saphires.readthedocs.io][18])
* **MCMC**：emcee（通用）+ dynesty/UltraNest（嵌套采样）。([Emcee][23])
* **解缠**：KOREL 或 FD3（主流）+ Spectangular（可变谱/GUI/CLI）。([Space ASU][26])
* **LLM**：OpenAI Structured Outputs + LangChain Tool Calling。([OpenAI Platform][30])