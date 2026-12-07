<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/01_summary_dark.svg">
  <img alt="Ben Zechman: civil and environmental engineering student at Wake Forest University, Class of 2027. Summary of experience, toolbox and contact." src="cards/01_summary_light.svg" width="100%">
</picture>

<br>

<a href="https://github.com/benzechman/uav-photogrammetry-structural-measurement">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/02_research_dark.svg">
  <img alt="Clayton Lab research: a five-script MATLAB pipeline that turns drone photogrammetry into measured structural members." src="cards/02_research_light.svg" width="100%">
</picture>
</a>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/03_arco_dark.svg">
  <img alt="ARCO/Murray National Construction: Project Management Intern, Industrial Team, May 2026 to August 2026." src="cards/03_arco_light.svg" width="100%">
</picture>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/04_nypa_dark.svg">
  <img alt="New York Power Authority: Civil/Structural Engineering Developmental Intern, June 2025 to August 2025." src="cards/04_nypa_light.svg" width="100%">
</picture>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/05_mccarthy_dark.svg">
  <img alt="McCarthy Engineering Associates: Civil Engineering Intern, May 2024 to August 2024." src="cards/05_mccarthy_light.svg" width="100%">
</picture>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/06_football_dark.svg">
  <img alt="Wake Forest University Football: Student Manager, then Defensive Student Assistant, August 2023 to January 2026." src="cards/06_football_light.svg" width="100%">
</picture>

<br>

<a href="https://claude.ai/artifact/L5r66M8fBkwAvu2PuxXq3G">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/07_projects_dark.svg">
  <img alt="Academic projects: Reynolds Railway streetcar study, McPherson Road redesign, structural engineering coursework." src="cards/07_projects_light.svg" width="100%">
</picture>
</a>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="cards/08_education_dark.svg">
  <img alt="Education: Wake Forest University, B.S. in Engineering, Civil and Environmental, Minor in Mathematics, May 2027. Certifications from Procore and Anthropic." src="cards/08_education_light.svg" width="100%">
</picture>

<br>

<p align="center">
  <a href="https://www.linkedin.com/in/benjamin-zechman">LinkedIn</a> |
  <a href="mailto:zechbd23@wfu.edu">Email</a> |
  <a href="https://claude.ai/artifact/6nhCG4uDQxnhLGCudsY5TE">Research website</a> |
  <a href="https://github.com/benzechman/uav-photogrammetry-structural-measurement">Research code</a> |
  <a href="https://claude.ai/artifact/L5r66M8fBkwAvu2PuxXq3G">Reynolds Railway map</a>
</p>

<details>
<summary><b>Full written version, with links</b></summary>

## About

I am a civil and environmental engineering student at Wake Forest University, minoring in mathematics, and I will graduate in Spring of 2027. My work so far falls in three places: structural engineering review and calculation tools at the New York Power Authority, trade buyout, closeout, and cost modeling at ARCO/Murray National Construction, and research in the Clayton Lab on turning drone photogrammetry into usable engineering measurements. I spent my first three years at Wake Forest on the football staff alongside my engineering coursework.

## Research

**Clayton Lab, Wake Forest University Department of Engineering** | Undergraduate Researcher | August 2025 to present

<p align="center"><img src="images/pipeline_lifecycle.png" alt="The measurement lifecycle: photo capture, five MATLAB scripts shown on a synthetic test truss, and a real water tower scan" width="100%"></p>
<p align="center"><em>The measurement lifecycle: photo capture, five MATLAB scripts on a synthetic test truss, and a real water tower scan.</em></p>

I am developing a UAV-based structural measurement pipeline that turns drone photogrammetry into usable engineering measurements. The inspiration is a low-cost alternative to LiDAR inspection: I priced the camera system item by item against three tiers of UAV LiDAR, and an entry-level LiDAR drone system costs about 7.6 times the likely camera kit. The capture for each structure uses only a DJI Mini 4 Pro and a handheld Sony a7 III, and Pix4D then generates the point cloud.

The point cloud runs through five scripts I wrote in base MATLAB with no toolboxes. S1 cleans out noise and stray points, S2 separates the structure from the ground, S3 splits it into flat surface patches, S4 joins the patches into members and measures each one, and S5 checks every member against the known truss. I researched the point-cloud methods behind each stage and coded the noise filtering, surface segmentation, and geometric primitive fitting myself, using AI coding agents to help build, audit, and batch-run the code.

- To test it, I constructed a synthetic system that generates progressively degraded models of a pedestrian bridge with known dimensions and traces each measurement failure back to the stage that caused it.
- I verified the pipeline on five synthetic point clouds of one truss with known member sizes and rising noise and clutter. On four of five it matched nine of nine members with a median length error under 0.7%.
- I have run the same scripts on field scans, including a steel water tower in Winston-Salem, and I am now working to verify them on further field examples.
- I wrote the EGR 381 research report, which we are looking to move to publication by the conclusion of my time at WFU.

**Code:** [uav-photogrammetry-structural-measurement](https://github.com/benzechman/uav-photogrammetry-structural-measurement) | **Report:** [Automated Structural Measurement from UAV Photogrammetry (PDF)](https://github.com/benzechman/uav-photogrammetry-structural-measurement/blob/main/report/Zechman_2026_Automated_Structural_Measurement_from_UAV_Photogrammetry.pdf) | **Website:** [Clayton Lab UAV structural measurement pipeline](https://claude.ai/artifact/6nhCG4uDQxnhLGCudsY5TE)

## Professional Experience

### ARCO/Murray National Construction (Design-Build), Chicago, IL

**Project Management Intern, Industrial Team** | May 2026 to August 2026

I worked on three projects in one summer, from buyout to closeout: I bought out trades on a new cross-dock warehouse, closed out two finished logistics centers, and compared dewatering vendors for a third site. I also reconciled an executed change order for senior project managers and presented the intern capstone on switchgear procurement.

**Trade buyout, 728k SF cross-dock distribution warehouse**

- Completed $1.4M of cumulative buyout across 7 trades, taking each one from its first bid package through leveling to an award recommendation.
- Prepared trade-specific bid instructions and solicitation packages, then ran my own bid round by phoning subcontractors directly and setting the bid timeline.
- Leveled competing proposals, catching unit pricing and quantity discrepancies between bidders and against the most up-to-date drawing sets.
- Ran bid analysis calls with each subcontractor individually, challenging quantities and unit prices against the competing bids without revealing where each bidder stood.
- Worked with subcontractors on value engineering alternatives to combat volatile pricing, then presented and defended my purchasing recommendations to company leadership.

**Closeout, two 210k SF industrial logistics centers**

- Built and carried the punch lists to completion for the shell warehouses and interior office buildouts, through the substantial completion of each building.
- Built and distributed the pre-punch list for the tenant improvement offices, then closed every item on it ahead of the formal punch.
- Coordinated outstanding work to closure across 6+ subcontractors, including riprap at the outfalls, site protection, hydroseeding, topsoil, and slab cleaning and sealing.
- Organized as-built drawings and warranty documentation for all trades for owner turnover.

**Bollard cost calculator (lifecycle cost model)**

- With a fellow intern, developed a parametric Excel lifecycle cost model that compares three steel bollard procurement methods (in-house fabrication, a pipe distributor, and a turnkey subcontract) across six U.S. markets.
- Integrated vendor quotes with material, fabrication, regional freight, and labor so one set of inputs prices all three methods in each market.
- Identified $5 to 20k in potential savings per project and presented the model to leadership.

**Dewatering vendor comparison model**

- Two dewatering vendors bid the same work in a lump-sum style and in unit rates, so I built a model that normalizes both onto one adjustable scenario and picks the cheaper vendor for each.

### New York Power Authority (NYPA), White Plains, NY

**Civil/Structural Engineering Developmental Intern** | June 2025 to August 2025

**ACI 318 calculation tool**

- Constructed an Excel calculation engine for ACI 318-14 sections 25.4 and 25.5. The user enters common project bar sizes and lengths, and it returns development lengths, lap splices, and hook embedments with pass or fail outputs and an assumption log.
- It enables quick shop drawing checks and cut a reinforcement check from hours to minutes.

**Mine Kill Boat Launch review, Blenheim-Gilboa Hydroelectric Project**

- Reviewed structural shop drawings and IFC plans for a new boat ramp and slab-on-grade, helping verify reinforcement and site details against ACI 318 and NYSDOT standards.
- Completed the concrete takeoffs for the project, including the main launch slab.

**Site visits and inspection**

- Visited the Mine Kill Boat Launch, the Niagara Bridge project, and St. Lawrence in Massena, where I observed reinforcement placement and ADA curb ramp construction and took field measurements.
- Tagged defects in Inspector 5 drone data for the St. Lawrence-FDR Power Project eel ladder, then wrote repair narratives that contractors could execute, covering the saw-cut, rebar cleaning and passivation, bonding agent, repair mortar, curing, and QC checks.

### McCarthy Engineering Associates, Inc., Reading, PA

**Civil Engineering Intern** | May 2024 to August 2024

- Reviewed stormwater management plans, BMPs, and land development plans against local codes for zoning, erosion control, drainage, and utilities.
- Delineated drainage areas in AutoCAD Civil 3D and modeled runoff in Hydraflow Hydrographs.
- Prepared and updated cost estimates, including my first estimate on the Stone House Park parking lot in Wyomissing and revisions to get estimates ready for escrow.
- Logged over 85 hours of surveying: as-built, boundary, topographic, and stakeout.

### Wake Forest University Football (ACC), Winston-Salem, NC

**Student Manager, then Defensive Student Assistant** | August 2023 to January 2026

I spent my first three years at Wake Forest on the football staff, starting as a student manager (2023 to 2024) and finishing as a defensive student assistant (2025) with the responsibilities of a graduate assistant, on a Division I athletics schedule.

- Signaled the defensive play calls from the sideline to on-field players in every game and practice of the 2025 season.
- Scouted each opponent on film for their running backs' tendencies in the red zone and presented the findings to the linebackers every Thursday morning.
- Tracked and distributed practice film to the defensive groups and contributed to weekly game planning meetings with the defensive staff.

## Academic Projects

**Reynolds Railway: Winston-Salem Streetcar Study** | Senior capstone, team of four | Fall 2026

My team is studying the feasibility of a five-station electric streetcar network linking Wake Forest's campuses, the Innovation Quarter, and healthcare hubs, with the City of Winston-Salem's Department of Transportation as our primary stakeholder. The project answers a transit system that only 1.3% of residents currently use.

- Built the team's traffic workbook and analyzed six University Parkway segments (4,212 m) with NCDOT counts.
- Found the busiest block at V/C 0.69 today, 1.38 with a lane removed, and 0.71 with the 2045 streetcar, so the streetcar can share the road.
- Proposed a five-way intersection redesign, led stakeholder outreach and the team schedule, and built a live corridor map: [Reynolds Railway Corridor Explorer](https://claude.ai/artifact/L5r66M8fBkwAvu2PuxXq3G).

**McPherson Road Stormwater and Corridor Redesign** | EGR 319 Environmental Engineering, team project | April 2026

- Sampled three stormwater points and found phosphorus at about 100 to 430 times and nitrate at about 8 to 23 times the limits used.
- Chose a one-way conversion from those results to cut emissions and free a lane for a sidewalk and a 4 to 5 ft bioswale that filters runoff.
- Co-prepared the plan overview and presented the problem statement, site walkthrough, and soil quality to our class.

**Structural Engineering Coursework** | EGR 332 | 2025 to 2026

- Built a four-sheet Excel calculator that sizes sawn lumber beams to NDS 2018 and ASCE 7-22 from 71 design values.
- Checked a 12 x 24 in reinforced concrete beam with three #9 bars: 256.2 kip-ft capacity over 220.0 kip-ft demand.
- Calculated ASCE 7 wind loads on Tribble Hall, a Wake Forest campus building.
- Modeled trusses and indeterminate frames in RISA-3D across multiple course projects, calculating the ASCE 7 dead, live, and wind loads applied to each.
- Final project: researching digital twins built from UAV and LiDAR scans, with NYPA's iSOC as the case study.

**Presentations:** How NYPA Shaped My Goals (Summer 2025); switchgear procurement intern capstone (ARCO/Murray, Summer 2026); Reynolds Railway design reviews and stakeholder presentation (Fall 2026).

## Skills

- **Data and modeling:** Python, MATLAB, RStudio, Microsoft Excel (cost leveling, lifecycle and risk modeling)
- **Engineering and BIM:** STAAD.Pro, RISA-3D, Autodesk Civil 3D, Autodesk Revit, SOLIDWORKS, Fusion 360, PTC Mathcad, Hydraflow Hydrographs
- **Construction management:** Procore, Bluebeam Revu, Microsoft Project
- **Reality capture:** Flyability Inspector 5 LiDAR, Pix4D, DJI drone photogrammetry

## Certifications

| Certification | Issuer | Issued | Credential |
| --- | --- | --- | --- |
| Procore Certified: Project Manager (Core Tools) | Procore Technologies | Jun 2026 | [Verify](https://verify.skilljar.com/c/tfh67ys4tihv) |
| Procore Certified: Project Manager (Project Management) | Procore Technologies | Jun 2026 | [Verify](https://verify.skilljar.com/c/5jnott4xxae3) |
| Procore Certified: Project Manager (Quality & Safety) | Procore Technologies | Jun 2026 | [Verify](https://verify.skilljar.com/c/5giwjryazn6z) |
| Building with the Claude API | Anthropic | Mar 2026 | [Verify](https://verify.skilljar.com/c/dwasp2n4iy4i) |
| Introduction to Model Context Protocol | Anthropic | Mar 2026 | [Verify](https://verify.skilljar.com/c/f7pgvowvww7p) |
| AI Fluency: Framework & Foundations | Anthropic | Mar 2026 | [Verify](https://verify.skilljar.com/c/qiu5m6vmvohv) |
| AI Fluency for Students | Anthropic | Mar 2026 | [Verify](https://verify.skilljar.com/c/nosvht47e2be) |

## Education

**Wake Forest University**, Winston-Salem, NC | B.S. in Engineering, Civil and Environmental Concentration, Minor in Mathematics | May 2027

- GPA: 3.53 overall, 3.81 in the Engineering major
- Dean's List in all six semesters so far (Fall 2023 to Spring 2026)
- Larry D. Smith Scholarship recipient, all four years

<details>
<summary>Courses</summary>

| Course | Title |
| --- | --- |
| EGR 111 | Introduction to Engineering: Thinking and Practice |
| EGR 112 | Introduction to Engineering Measurement and Analysis |
| EGR 211 | Materials and Mechanics |
| EGR 212 | Transport Phenomena |
| EGR 213 | Mechanical Computer Aided Design I |
| EGR 311 | Control Systems and Instrumentation |
| EGR 312 | Computational Modeling in Engineering |
| EGR 313 | Capstone Design I |
| EGR 314 | Capstone Design II (in progress) |
| EGR 315 | Capstone Design III (Spring 2027) |
| EGR 319 | Environmental Engineering |
| EGR 332 | Structural Engineering (in progress) |
| EGR 355 | Engineering Economics |
| EGR 381 | Engineering Research (in progress) |

**Math minor:** Calculus I and II, Multivariable Calculus, Linear Algebra, Differential Equations, Multivariable Analysis, Mathematics and Social Justice, Statistics

</details>

## Connect

- LinkedIn: [linkedin.com/in/benjamin-zechman](https://www.linkedin.com/in/benjamin-zechman)
- Email: [zechbd23@wfu.edu](mailto:zechbd23@wfu.edu)
- Portfolio view of this profile: [checkmygit.com/benzechman](https://checkmygit.com/benzechman)

</details>
