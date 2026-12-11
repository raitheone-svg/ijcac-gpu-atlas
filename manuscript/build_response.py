#!/usr/bin/env python3
"""Generate the point-by-point response-to-reviewer letter as a PDF."""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

import os as _os0
OUT = _os0.path.join(_os0.path.dirname(_os0.path.abspath(__file__)), "Response-to-Reviewer-IJCAC.pdf")
s = getSampleStyleSheet()
BODY = ParagraphStyle("b", parent=s["Normal"], fontName="Times-Roman", fontSize=10.5,
                      leading=14.5, alignment=TA_JUSTIFY, spaceAfter=7)
H = ParagraphStyle("h", parent=s["Normal"], fontName="Times-Bold", fontSize=11.5,
                   leading=15, spaceBefore=9, spaceAfter=3, keepWithNext=1)
TITLE = ParagraphStyle("t", parent=s["Normal"], fontName="Times-Bold", fontSize=15,
                       leading=19, spaceAfter=8)
RC = ParagraphStyle("rc", parent=BODY, fontName="Times-Italic", textColor="#444444",
                    spaceAfter=3)
st = []
def P(t, sty=BODY): st.append(Paragraph(t, sty))

P("Response to Reviewer Comments", TITLE)
P("Manuscript: <i>A Living, Reproducible Performance-Per-Dollar Atlas for Cloud "
  "Graphics Processing Units: An Open Framework Using Public Benchmark Results and "
  "Cloud Pricing Interfaces</i>")
P("We thank the reviewer for a rigorous and constructive assessment. The central "
  "message, that the issue is not the absence of costly experiments but the lack "
  "of independently verifiable evidence, guided this revision. We have "
  "strengthened traceability, provided a runnable artifact, validated the spot "
  "model by simulation, added feasibility gating, baselines, and sensitivity "
  "analysis, and corrected the latency and carbon framing. Throughout, modeled "
  "and estimated quantities are now labeled as such and separated from "
  "observations. Point-by-point responses follow; reviewer comments are in "
  "italics.")

P("1. Benchmark data traceability (Critical)", H)
P("<i>Exact MLPerf identifiers and workload definitions missing; scaled hour "
  "estimates are not demonstrated runs.</i>", RC)
P("Performance values are now explicitly labeled analytical estimates scaled from "
  "a reference throughput (Equation 1), with the reference taken from the "
  "datacenter closed division of MLPerf Training version 4.0 and 4.1; they are "
  "separated throughout from measured observations. We added a feasibility gate "
  "based on aggregate accelerator memory: the large-model pre-training task "
  "requires at least 320 gigabytes, so the single-accelerator cells (for example "
  "the former 3,456-hour T4 entry) are now left blank rather than scaled. The "
  "normalization calculation is stated, and the artifact exposes the accelerator "
  "ontology and per-cell inputs. A missing-data policy was added: absence is "
  "recorded as absence.")

P("2. Missing reproducibility artifact (Critical)", H)
P("<i>Repository link is a placeholder; no runnable artifact supplied.</i>", RC)
P("A complete runnable artifact now accompanies the paper: the public input "
  "files, the accelerator normalization mapping, the computation implementing "
  "Equations 1 to 5 (training, Monte Carlo spot, inference, carbon, decision), the "
  "figure and equation scripts, a dependency list, and a README whose table maps "
  "each paper Table and Figure to the exact command that regenerates it. The "
  "repository link remains a placeholder for the camera-ready version; for "
  "double-blind review the artifact is supplied as anonymized supplementary "
  "material.")

P("3. Interruption-rate methodology (Critical)", H)
P("<i>Price volatility is not interruption probability; text contradicts itself; "
  "Equation 2 uses baseline rather than elapsed time; 1.41-hour optimum is not "
  "validation.</i>", RC)
P("Equation 2 is now identified as a first-order approximation, with assumptions "
  "and units stated. It is validated by a seeded Monte Carlo simulation that "
  "models repeated interruptions as a Poisson process on the elapsed timeline "
  "over twenty thousand trials: the closed-form occupied time of 25.82 hours "
  "matches the simulation mean of 25.85 hours to within 0.14 percent (new Figure "
  "4). We report the break-even spot discount (about seven percent) and state "
  "that the 1.41-hour optimum is parameter-consistent, with the simulation, not "
  "the optimum, providing validation. The interruption rate is now described "
  "consistently as a documented, swept parameter, not a quantity read from price "
  "volatility.")

P("4. Limited empirical coverage (Major)", H)
P("<i>Nine configurations and one workload each do not establish a general "
  "atlas.</i>", RC)
P("We added a second training workload (image-classification training, feasible "
  "on every system) alongside the memory-bound pre-training task (feasible only "
  "on the eight-way systems), which demonstrates the per-workload and feasibility "
  "points directly. We have reframed the section honestly as a reproducible "
  "methodology demonstration on a labeled snapshot rather than an exhaustive "
  "atlas, and broader coverage across more workloads, regions, and snapshots is "
  "deferred to the live repository. We did not manufacture additional "
  "configurations, which would reintroduce the unverifiable numbers this review "
  "rightly flags.")

P("5. Outdated snapshot (Major)", H)
P("<i>February 2025 snapshot weakens the living-atlas claim; newer rounds "
  "exist.</i>", RC)
P("The snapshot is retained and now explicitly labeled a historical baseline, "
  "with the refresh mechanism documented and newer rounds (MLPerf Training "
  "version 6.1) noted. A live price refresh was deferred because the authoring "
  "environment lacked authenticated pricing-interface access; the pipeline is "
  "built to perform it, and the limitation is stated honestly.")

P("6. Inference latency proxy (Critical)", H)
P("<i>Inverse throughput is not measured latency; unit conversion required.</i>", RC)
P("The proxy is relabeled a relative latency index (ordinal), used only to order "
  "systems on the frontier; all latency-guarantee language is removed, and we note "
  "that scenario-specific MLPerf Inference latency results are required for a "
  "genuine guarantee. The unit conversion is now explicit in the text and the "
  "equation: queries per dollar equals queries per second times 3,600 divided by "
  "the hourly price (the pipeline already computed it this way).")

P("7. Carbon estimation (Major)", H)
P("<i>Uniform 100-watt host overhead unjustified; sources and price differences "
  "under-documented.</i>", RC)
P("Host overhead now scales with accelerator count (a fixed per-node term plus a "
  "per-accelerator share) rather than a uniform constant. Emissions are reported "
  "as estimated operational quantities with a sensitivity band from sweeping power "
  "usage effectiveness and utilization (new Table 4 and whiskers in Figure 6), "
  "with regions and intensity sources recorded. The claim about a cleaner region "
  "carrying little or no premium is softened to require verification against the "
  "live rate card.")

P("8. Decision model and novelty (Major)", H)
P("<i>Conventional normalization; cheap but infeasible systems can rank "
  "highly.</i>", RC)
P("The decision rule is now applied only after the feasibility filter, so an "
  "infeasible system can never be recommended. We added cost-only, "
  "performance-only, and on-demand-only baselines that bracket the weighted "
  "result, and a rank-stability measure (share of top-rank under weight "
  "perturbation); the top pick for the cost-sensitive profile is stable across "
  "one hundred percent of perturbed draws.")

P("Medium and low-priority items", H)
P("We added explicit research questions to the introduction, a pipeline "
  "architecture diagram (new Figure 1), a missing-data policy, and an expanded "
  "limitations section that also defers committed-use and reserved pricing with a "
  "stated rationale. The earlier description of benchmark spread was corrected: it "
  "is reported as an observed range and explicitly not treated as a statistical "
  "confidence interval. On formatting, orphaned headings were eliminated so each "
  "heading stays with its content, the equations are rendered as typeset images "
  "(restoring the Greek symbols that the previous font dropped), and the "
  "references follow APA style.")

P("Summary", H)
P("The revision concentrates on the reviewer's central concern: independently "
  "verifiable evidence. Every reported number is now either an openly sourced "
  "input, a labeled modeled estimate regenerable by the released pipeline, or a "
  "simulation result with a fixed seed. We believe these changes address the "
  "critical and major comments in full and place the manuscript on the "
  "traceability-and-reproducibility footing the review calls for.")

SimpleDocTemplate(OUT, pagesize=letter, topMargin=0.9*inch, bottomMargin=0.9*inch,
                  leftMargin=1.0*inch, rightMargin=1.0*inch,
                  title="Response to Reviewer").build(st)
print("wrote", OUT)
