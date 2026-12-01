# Why I Built PipeGuard: Research and Project Rationale

## 1. Where the idea started

I wanted to build a small software prototype that could be relevant to the real work surrounding Ice Stupas in Ladakh, rather than making a generic climate dashboard or an application that only looked impressive in a demo.

The first question was broad: **where could a software tool be useful in an Ice Stupa system?** I began by looking at how artificial ice reservoirs work, what operational challenges have been documented, and what monitoring and automation work was already publicly described.

That research changed the direction of the project. Instead of assuming that the main need was another tool to control water flow or predict ice growth, I looked for a narrower problem where a software prototype could make a useful contribution without pretending to replace field engineering.

## 2. What I researched

The following sources informed the project-scoping discussions. They are listed so that readers can inspect the evidence themselves. This is a record of the background material consulted during development, not a claim that every source was read cover to cover.

### A. Research on artificial ice reservoirs and operational observations

**Balasubramanian, S., Hoelzle, M., Lehning, M., Bolibar, J., Wangchuk, S., Oerlemans, J., & Keller, F. (2022). “Influence of Meteorological Conditions on Artificial Ice Reservoir (Icestupa) Evolution.” _Frontiers in Earth Science_, 9.**

[Read the paper](https://doi.org/10.3389/feart.2021.771342)

This peer-reviewed study was particularly important to the direction of PipeGuard. In its fountain observations, the authors report that continuous discharge-rate measurement was unsuccessful at the study sites because of data-logger malfunctions associated with the flowmeter. The paper also reports pipeline-freezing events at the Indian site that interrupted discharge.

Those observations do not establish that every Ice Stupa installation has the same instrumentation problems. They do show why the quality and continuity of operational measurements matter when trying to understand what happened during a period of interrupted flow.

**Nüsser, M., Dame, J., Kraus, B., Baghel, R., & Schmidt, S. (2019). “Socio-hydrology of ‘artificial glaciers’ in Ladakh, India: assessing adaptive strategies in a changing cryosphere.” _Regional Environmental Change_, 19, 1327–1337.**

[Read the paper](https://doi.org/10.1007/s10113-018-1372-0)

This study provides broader context on the different types of ice reservoirs in Ladakh, their environmental and social setting, and the factors that can affect their performance. It is useful background for understanding why a software tool should be cautious about generalising from one site or one season to another.

### B. Public information about HIAL's work and automation

**Aditya Dev, “New tech for ice stupas to beat Ladakh water woes,” _The Times of India_, 20 March 2025.**

[Read the report](https://timesofindia.indiatimes.com/india/new-tech-for-ice-stupas-to-beat-ladakh-water-woes/amp_articleshow/119228263.cms)

This report describes HIAL's Phyang automation work, including temperature and humidity sensors, monitoring of internal pipe temperature and surrounding conditions, and motorised valves that divert or restore water flow according to conditions.

This mattered to the project decision: building another basic temperature-triggered valve-control concept would risk duplicating work already publicly described. PipeGuard was therefore scoped as a software-side telemetry review and incident-reconstruction prototype, not as a replacement control system.

**HIAL Ice Stupa public website**

[Visit the HIAL Ice Stupa website](https://icestupa.hial.edu.in/)

The public site provides context on Ice Stupa operation and displays environmental information such as temperature, humidity, wind and water temperature, along with an ice-feasibility indicator. It helped ground the project in the kinds of environmental measurements associated with Ice Stupa monitoring. The public website does not, by itself, establish what internal datasets, tools or workflows HIAL uses.

**HIAL Annual Report 2020–21**

[Read the annual report](https://www.hial.edu.in/static/anualreport/annual%20report%202020-21.pdf)

The report describes weather-station installations at Ice Stupa locations and collaboration with the University of Aberdeen on site-suitability analysis. This reinforced the importance of measured environmental conditions and of treating site-specific data carefully.

## 3. Choosing the problem: PipeGuard or MeltMap?

During early scoping, I considered two broad directions:

- **MeltMap:** a tool focused on estimating ice growth, melting or potential water availability.
- **PipeGuard:** a tool focused on reviewing operational telemetry, identifying suspicious data patterns and reconstructing the timeline around possible interruptions.

MeltMap was an interesting direction, but a credible estimate of ice volume or future water availability would require reliable site-specific inputs, calibration and validation. A simplified model built without those data could create a misleading impression of precision.

PipeGuard offered a more bounded first prototype. The research had documented both flow interruptions and measurement difficulties, while public reporting described ongoing automation work. That suggested a useful software question that did not require me to invent an ice-growth model or duplicate the control logic:

**When a flow interruption or unusual reading appears in a telemetry record, can the available data be checked and the sequence of events reconstructed transparently?**

I chose PipeGuard because it could demonstrate a concrete workflow using a clearly defined input format, while keeping its limitations visible.

## 4. The idea behind PipeGuard

PipeGuard is designed around two related tasks:

1. **Telemetry integrity:** check whether the uploaded records are complete, parseable and chronologically usable, and flag issues such as missing values, duplicate timestamps, irregular sampling intervals and broadly implausible values.
2. **Operational event review:** identify selected patterns in flow, temperature and logged valve state, group related readings into event episodes, and show the surrounding timeline so a person can investigate further.

The aim is not to make an automated diagnosis. It is to make the available evidence easier to inspect.

For example, low flow while a valve is reported open and temperatures are low may be a pattern worth investigating. It does not prove that a pipe is frozen. Similar readings could arise from a blockage, upstream supply interruption, valve problem, sensor issue or logger fault. More channels, system context and field inspection would be needed to distinguish these possibilities.

## 5. How the research influenced the prototype's boundaries

The research shaped not only what I built, but also what I deliberately did not claim:

- **No duplicate control system:** PipeGuard does not open, close or control valves.
- **No unsupported root-cause claims:** it flags patterns for review rather than declaring a pipe frozen or a component faulty.
- **No invented field data:** the bundled demonstration dataset is synthetic and is labelled as such.
- **No claim of calibrated thresholds:** the current thresholds and plausibility bounds are illustrative, not tuned to a particular Ice Stupa installation.
- **No claim of HIAL deployment or affiliation:** this is an independent student prototype, not an official HIAL tool.
- **No claim that HIAL lacks similar software:** public sources are not enough to establish what internal monitoring, logging or incident-review tools are already in use.

These boundaries are important. A prototype can demonstrate a workflow without being ready for operational use.

## 6. What would be needed to make it genuinely useful in the field

The next stage would depend on discussion with the people who understand the actual installation. With permission, useful inputs would include:

- the real sensor and telemetry channel list, with units and sensor locations;
- the sampling interval and timestamp/time-zone conventions;
- clarification of whether valve state is a command or a measured physical position;
- pressure or other channels, if available;
- anonymised historical records covering both normal operation and operator-reviewed incidents; and
- feedback from operators or engineers on which events matter and what false-alarm rate would be acceptable.

The prototype could then be adapted and evaluated against real, labelled records. Until that work is done, its outputs should be treated as exploratory indicators only.

## 7. What I learned from the process

The main lesson from this project was that a useful technical idea does not always need to be the biggest or most complicated one. Reading about the physical system, checking what work was already being done, and noticing the limitations of available measurements helped narrow the project to a smaller question that software could address responsibly.

PipeGuard is my attempt to turn that question into a working, inspectable prototype: not a claim to have solved Ice Stupa operations, but a starting point for a more informed conversation about telemetry quality and operational event review.

---

## References and links

1. Balasubramanian, S. et al. (2022). *Influence of Meteorological Conditions on Artificial Ice Reservoir (Icestupa) Evolution.* Frontiers in Earth Science. https://doi.org/10.3389/feart.2021.771342
2. Nüsser, M. et al. (2019). *Socio-hydrology of “artificial glaciers” in Ladakh, India: assessing adaptive strategies in a changing cryosphere.* Regional Environmental Change. https://doi.org/10.1007/s10113-018-1372-0
3. Dev, A. (20 March 2025). *New tech for ice stupas to beat Ladakh water woes.* The Times of India. https://timesofindia.indiatimes.com/india/new-tech-for-ice-stupas-to-beat-ladakh-water-woes/amp_articleshow/119228263.cms
4. HIAL. *Ice Stupa.* https://icestupa.hial.edu.in/
5. HIAL. *Annual Report 2020–21.* https://www.hial.edu.in/static/anualreport/annual%20report%202020-21.pdf
