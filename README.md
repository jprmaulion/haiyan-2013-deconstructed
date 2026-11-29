# Deconstructing Haiyan
### Super Typhoon Yolanda (2013), Phase by Phase

*A commemoration notebook, thirteen years after 8 November 2013*

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![Data: JTWC / IBTrACS](https://img.shields.io/badge/data-JTWC%20%2F%20IBTrACS-lightgrey.svg)

> In memory of the 6,300 people who died in the Philippines when Haiyan, known locally as Yolanda, made landfall on 8 November 2013, and of the more than 1,000 who were never found.

![Graphical abstract](figures/graphical_abstract.png)

## TL;DR

Haiyan's life splits cleanly into six phases: a day of organizing, two days of rapid strengthening, a last climb to its 170-knot peak, a day crossing the Visayas, two days over the South China Sea, and a final collapse over Vietnam and China. The phase that matters most is the third: Haiyan was still strengthening as it approached the Philippines and held its peak to about 110 km from the coast, less than three hours before its first landfall at Guiuan. It grew along one clean S-curve and it was compact, with a gale-force zone about 460 km across at the coast. Typhoon Champi (2026) was the opposite on every count: two growth surges, a peak far out at sea, and a wide but weaker storm when it reached Taiwan.

![Haiyan, every 6 hours](figures/haiyan_track.gif)

## About

**North Star question:** What were the phases of Haiyan's life, and what state was it in when it reached the Philippines?

**Short answer:** Six phases, found from the wind record alone. The strengthening phases end within hours of the first landfall: Haiyan arrived at its strongest, moving fast, and its compact core struck Eastern Samar and Leyte at full force.

### Key results

| Measure | Value |
|---|---|
| Track used | IBTrACS v04r01 final best track (JTWC 1-minute winds), 3 Nov 06:00 to 11 Nov 06:00 UTC |
| Track length | about 6,070 km in 8 days |
| Peak | 170 kt (315 km/h), 895 hPa; first reached 7 Nov 12:00 UTC about 310 km off the coast, still held at 18:00 UTC about 110 km out |
| First landfall | Guiuan, Eastern Samar, 04:40 on 8 Nov Philippine time (PAGASA); winds 170 kt 2.7 h before and 165 kt 3.3 h after |
| Forward speed on the final approach | about 39 km/h |
| Phases (BIC rule) | 6: organizing (+13 kt/day), rapid strengthening (+54), last climb (+19), crossing the islands (-53), South China Sea (-24), Vietnam and China (-50) |
| Energy (ACE) | 38.2 in all; 59% spent inside the Philippine Area of Responsibility; 21% while crossing the islands |
| Growth law | Logistic (one S-curve), weight 0.85; two-stage logistic 8.6 AICc behind |
| Near Tacloban | strongest within 300 km of Tacloban = its 170 kt peak (about 220 km out, 02:00 on 8 Nov Philippine time); 165 kt, 899 hPa at the position closest to the city (about 40 km) |
| At the coast, Haiyan vs Champi | Haiyan 165 kt, 899 hPa, gale zone about 460 km across; Champi 95 kt, 951 hPa, gale zone about 875 km across |
| ENSO in November 2013 | Neutral (Niño 3.4 at 0.0 °C, NOAA CPC) |

## Repository Structure

```
haiyan-2013-deconstructed/
├── deconstructing_haiyan.ipynb     the notebook
├── haiyan_utils.py                 loading, phase finding, energy, maps, animations, comparison
├── prepare_data.py                 how the Haiyan track file was cut from IBTrACS (not needed to run the notebook)
├── data/
│   ├── haiyan_2013_track.csv       Haiyan's 6-hourly track with pressure and storm size
│   ├── champi_2026_track.csv       Champi's track, copied from the Champi repository (for the comparison)
│   ├── land_wpac.geojson           coastlines for maps and distances
│   └── README.md                   sources, columns and download links
├── figures/                        maps, charts, two GIFs and the graphical abstract (refreshed on run)
├── results/                        tables and summary.json (refreshed on run)
├── requirements.txt
└── LICENSE
```

## How to Reproduce

Works in any Jupyter environment (JupyterLab, VS Code, DataLab, Kaggle and others).

```bash
git clone https://github.com/jprmaulion/haiyan-2013-deconstructed.git
cd haiyan-2013-deconstructed
pip install -r requirements.txt
```

Then open `deconstructing_haiyan.ipynb` and run all cells. It takes about two minutes (most of it the phase search and the animations) and needs no internet: the processed data files ship in `data/`.

## Data

- **Haiyan:** IBTrACS v04r01, NOAA NCEI, western North Pacific file, final best track, JTWC fields (31W, 2013); starts at the first position at tropical-depression strength (25 kt).
- **Champi:** JTWC working best track for 29W (2026), from the Champi repository.
- **Landfall times:** PAGASA (Paciente, 2014) and the IRIDeS fact-finding report.
- **Coastlines:** Natural Earth 1:50m land, public domain.

Data dictionary and source links in the notebook's Data section and in [`data/README.md`](data/README.md).

## Methods

1. Trace the track, mark the six Philippine landfalls, animate it.
2. Measure the journey: peak, landfall bracket, forward speed, largest 24-hour changes.
3. Find the phases: a continuous piecewise-straight fit to the wind, with every placement of breaks tried and the number of phases chosen by BIC (fewest phases within 6 BIC points of the best).
4. Count the energy: accumulated cyclone energy by phase and inside the Philippine Area of Responsibility.
5. Revisit the growth-curve contest from the Champi notebook.
6. Compare arrivals: wind against distance to the coast for Haiyan and Champi, and the same phase rule applied to Champi.
7. Zoom in on Tacloban: distance circles around the city, each position labeled, plus an animation of the approach; peak vs strongest within 300 km.
8. Compare size and pressure at the coast.

## Known Limitations

- Winds are satellite-based estimates; agencies disagree on Haiyan's peak, so one agency (JTWC) is used throughout.
- The phase count depends on the BIC threshold and minimum segment length; the BIC table is shown in full.
- Landfall falls between 6-hourly positions, so the wind at landfall is bracketed, not measured.
- Storm surge, the deadliest hazard, is discussed from the literature, not modeled.
- Two storms illustrate a contrast; they do not establish a rule.

## Future Work

- Apply the phase rule to every western Pacific super typhoon since 1980: how often does a storm reach land in a strengthening phase, and is that more common in some ENSO phases than others?
- Add rainfall and surge observations to the energy budget, so it measures what people experience, not only wind.
- Link to the Champi series: Part 2 (The Split) asks how El Niño and La Niña reshape typhoon tracks; Haiyan is a useful ENSO-neutral reference point.

## Related

Part 1 of the Champi series, *Does a Typhoon Grow Like a Population? Growth-Curve Models of Typhoon Champi (2026)*: https://github.com/jprmaulion/champi-2026-typhoon-runway

## How This Was Made

This is my project. I conceived it as a commemoration of Yolanda, chose the questions (what phases Haiyan went through, and what state it was in when it reached the Philippines), decided to compare it with Typhoon Champi (2026) and to focus on Tacloban, sourced the data, and made the design and editorial decisions throughout, including what each figure shows and what was cut. I ran the analysis and, before release, re-ran the notebook and had its headline numbers and key references checked against the outputs and source documents.

I used Claude (Anthropic; Claude Opus 5.5) as a coding and writing assistant: it drafted the analysis code and first versions of the text under my direction. I am responsible for the content.

## Citation

If you use this work, please cite:

J. P. Maulion, "Deconstructing Haiyan: Super Typhoon Yolanda (2013), Phase by Phase," GitHub repository, 2026. [Online]. Available: https://github.com/jprmaulion/haiyan-2013-deconstructed

## License

Code: MIT. Data remain under their original terms (IBTrACS and JTWC: U.S. government, public; Natural Earth: public domain).

## Tags

`typhoon` `tropical-cyclone` `haiyan` `yolanda` `philippines` `ibtracs` `jtwc` `western-north-pacific` `climate-science` `change-point` `piecewise-regression` `data-visualization` `python` `jupyter-notebook`
