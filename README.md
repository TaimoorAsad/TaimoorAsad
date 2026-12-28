<table width="100%" cellspacing="0" cellpadding="0">
  <tr>
    <td valign="middle" width="80%">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
        <source media="(prefers-color-scheme: light)" srcset="assets/header-light.svg">
        <img alt="Mohammad Taimoor Asad — SEECS, NUST · TUKL R&amp;D Lab — Checkable, provenance-aware AI" src="assets/header-light.svg" width="100%">
      </picture>
    </td>
    <td valign="middle" align="right" width="20%">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="assets/hero-mark-dark.gif">
        <source media="(prefers-color-scheme: light)" srcset="assets/hero-mark-light.gif">
        <img alt="Animated geometric Swiss kinetic mark" src="assets/hero-mark-light.gif" width="120">
      </picture>
    </td>
  </tr>
</table>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-01-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-01-light.svg">
  <img alt="01 Research Statement" src="assets/divider-01-light.svg" width="100%">
</picture>

Final-year Software Engineering student at **SEECS, NUST** (expected June 2027) and AI/ML Research Intern at **TUKL R&D Lab**. I build AI prototypes where outputs stay inspectable: supporting evidence, uncertainty, and known limitations remain visible beside every prediction instead of being collapsed into a single score.

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-02-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-02-light.svg">
  <img alt="02 Current Questions" src="assets/divider-02-light.svg" width="100%">
</picture>

1. **Cardiac MRI offset selection:** How can multimodal evidence and gated LLM arbitration keep 3.0T bSSFP frequency-offset selection local, reproducible, and auditable?
2. **Biomedical KG safety:** Do knowledge-graph drug-repurposing models rank harmful or contraindicated drugs beside true treatments — and how can polarity blindness be mitigated?
3. **Fallback-safe edge AI:** How should resource-constrained edge ML systems degrade gracefully when sensors fault or network connectivity drops?

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-03-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-03-light.svg">
  <img alt="03 Method and Research Map" src="assets/divider-03-light.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/freqscout-pipeline-dark.gif">
  <source media="(prefers-color-scheme: light)" srcset="assets/freqscout-pipeline-light.gif">
  <img alt="FreqScout 3.0T bSSFP cardiac MRI pipeline showing real de-identified -100 Hz, 0 Hz, and +100 Hz slices alongside the three audit stages: Segment, Vote, and Expose" src="assets/freqscout-pipeline-light.gif" width="100%">
</picture>

<sub><em>Fig. 01 — FreqScout Studio pipeline with real de-identified 3.0T bSSFP cardiac MRI slices (−100 Hz, 0 Hz, +100 Hz; zero PHI). The off-resonance dark-band degradation at +100 Hz contrasts with the clean 0 Hz myocardium/blood-pool contour. Reproducible generator script: <a href="scripts/generate_assets.py">scripts/generate_assets.py</a>.</em></sub>

<br><br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/research-map-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/research-map-light.svg">
  <img alt="Research pillar by project dot matrix mapping Medical Imaging AI, Checkable/Safe Reasoning, and Fallback-Safe Edge AI across five projects" src="assets/research-map-light.svg" width="100%">
</picture>

<sub><em>Fig. 02 — Filled dots mark the primary research pillar; outlined rings mark shared checkability themes across imaging and reasoning work.</em></sub>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-04-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-04-light.svg">
  <img alt="04 Research Projects" src="assets/divider-04-light.svg" width="100%">
</picture>

| Project | Details |
| :--- | :--- |
| **[FreqScout Studio](https://github.com/TaimoorAsad/FreqScout)**<br><sub>`IN PROGRESS`</sub> | **Question:** How to make 3.0T bSSFP cardiac MRI frequency-offset selection (`-150 Hz` to `+150 Hz`) local and auditable?<br>**Approach:** 7-step local research workbench combining DICOM loading (zero PHI leaves the machine), LV/MYO/RV consensus segmentation, BFM/homogeneity curve analysis, a 3-method consistency vote, and gated LLM arbitration.<br>**Status:** Working prototype with agent trace, uncertainty/limitations panel, and local `.md`/`.pdf` export. [Code](https://github.com/TaimoorAsad/FreqScout) |
| **[Cure or Cause?](https://github.com/dmunish/deep-learning)**<br><sub>`COLLABORATIVE · MS. IN PREP`</sub> | **Question:** Do biomedical knowledge-graph drug-repurposing models rank contraindicated drugs beside true treatments?<br>**Approach:** Constructs benefit sets (`57,835` pairs) vs. 3-tier harm sets (`11,379` explicit contraindications) on OptimusKG v3.2 with analogue-aware, leakage-free splits; audits graph heuristics, `TxGNN`, `RotatE` polarity ablations, and `Qwen3-8B`.<br>**Status:** Tier 1 evaluation completed; Typst manuscript and slides drafted inside the collaborative repository (5 commits contributed). [Code](https://github.com/dmunish/deep-learning) |
| **[ADRE-CXR](https://github.com/moazzam71005/Agentic_Document_Reasoning_for_evidence-grounded_chest_X-ray_report_generation)**<br><sub>`COLLABORATIVE · ACTIVE`</sub> | **Question:** Can chest X-ray report generation actively look for missing evidence before drafting a clinical summary?<br>**Approach:** Adapts the ADRE agentic document-reasoning method so an LLM agent identifies missing evidence and retrieves medical references prior to report writing.<br>**Status:** Active collaborative repository. [Code](https://github.com/moazzam71005/Agentic_Document_Reasoning_for_evidence-grounded_chest_X-ray_report_generation) |
| **[Predictive Smart Irrigation with Edge AI](https://github.com/TaimoorAsad/Smart-Irrigation-IOT)**<br><sub>`COMPLETED · TEAM`</sub> | **Question:** Can soil moisture be forecasted directly on a microcontroller with safe offline degradation?<br>**Approach:** ESP32 + LoRa SX1278 + MQTT pipeline running an INT8 quantized MLP (`8→24→16→6`, `0.72 KB`) with a 3-tier controller (`ONLINE_FORECAST_AI` → `OFFLINE_EDGE_AI` → `SAFE_THRESHOLD_FALLBACK`).<br>**Finding:** Overall RMSE `0.853%` (proposal target `< 3.0%`), `R² = 0.9822` on the chronological 80/20 test split of 2,160 hourly rows. [Code](https://github.com/TaimoorAsad/Smart-Irrigation-IOT) |
| **[Solar PV Panel Fault Classification](https://github.com/TaimoorAsad/Solar-PV-Panel-Fault-Classification-Using-Panel-Focused-Preprocessing-and-EfficientNetV2)**<br><sub>`COMPLETED`</sub> | **Question:** Can 6-class solar panel fault classification run efficiently for edge inspection?<br>**Approach:** Panel-focused preprocessing paired with EfficientNetV2B0 transfer learning and Keras/TFLite (`FP32` + `INT8`) export.<br>**Status:** Completed preprocessing, training, evaluation, and latency-benchmark notebooks. [Code](https://github.com/TaimoorAsad/Solar-PV-Panel-Fault-Classification-Using-Panel-Focused-Preprocessing-and-EfficientNetV2) |

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-05-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-05-light.svg">
  <img alt="05 Methods and Tools" src="assets/divider-05-light.svg" width="100%">
</picture>

- **ML & Imaging:** Python · PyTorch · TensorFlow · TensorFlow Lite (INT8 quantization)
- **Agentic & LLM Systems:** LangGraph · RAG · Evidence-grounded evaluation pipelines
- **Systems & Edge:** TypeScript · Next.js · Node.js · FastAPI · n8n · MQTT · ESP32 · LoRa

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/divider-06-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/divider-06-light.svg">
  <img alt="06 Experience and Contact" src="assets/divider-06-light.svg" width="100%">
</picture>

**Experience**
- **AI/ML Research Intern, TUKL Research and Development Lab, NUST** — Agentic reasoning for automatic frequency-offset selection in cardiac MRI.
- **Cybersecurity Intern, Cybersecurity Zone, NSTP (NUST) with AgIStreams** — Network vulnerability analysis combining Nmap, Metasploit, and LLM-based reporting.
- **AI & Machine Learning Intern, Murabbi Pvt Ltd** — Prediction and classification models, and a CNN pipeline for skin-cancer detection from dermoscopic images.
- **Freelance AI Developer** — AI chatbots, agents, n8n automations, and full-stack web apps on [Fiverr](https://www.fiverr.com/taimoor788).

**Collaboration & Contact**  
Completing my Bachelor of Software Engineering at SEECS, NUST (expected June 2027) and preparing for a master's in data engineering and artificial intelligence. Open to research collaborations on **medical-imaging AI**, **provenance-aware agentic evaluation**, and **M.Sc. opportunities**.

GitHub: [@TaimoorAsad](https://github.com/TaimoorAsad)
