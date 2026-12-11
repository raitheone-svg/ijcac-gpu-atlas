#!/usr/bin/env python3
"""Generate the IJCAC-style research manuscript as a PDF (APA references)."""
import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image)
from reportlab.lib import colors

import os as _os0
OUT = _os0.path.join(_os0.path.dirname(_os0.path.abspath(__file__)), "Performance-Per-Dollar-Atlas-Cloud-GPUs-IJCAC.pdf")

styles = getSampleStyleSheet()
BODY = ParagraphStyle("body", parent=styles["Normal"], fontName="Times-Roman",
                      fontSize=11, leading=15.5, alignment=TA_JUSTIFY,
                      spaceAfter=8, firstLineIndent=18)
BODY0 = ParagraphStyle("body0", parent=BODY, firstLineIndent=0)
H1 = ParagraphStyle("h1", parent=styles["Normal"], fontName="Times-Bold",
                    fontSize=12.5, leading=16, spaceBefore=12, spaceAfter=6,
                    alignment=TA_LEFT, keepWithNext=1)
H2 = ParagraphStyle("h2", parent=styles["Normal"], fontName="Times-BoldItalic",
                    fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4,
                    keepWithNext=1)
TITLE = ParagraphStyle("title", parent=styles["Normal"], fontName="Times-Bold",
                       fontSize=18, leading=22, spaceAfter=10, alignment=TA_LEFT)
AUTH = ParagraphStyle("auth", parent=styles["Normal"], fontName="Times-Roman",
                      fontSize=10.5, leading=14, spaceAfter=2)
ABSHEAD = ParagraphStyle("abshead", parent=H1, fontSize=12, spaceBefore=14)
ABST = ParagraphStyle("abst", parent=BODY0, fontSize=10.5, leading=14)
REF = ParagraphStyle("ref", parent=styles["Normal"], fontName="Times-Roman",
                     fontSize=10.5, leading=14, alignment=TA_JUSTIFY,
                     spaceAfter=7, leftIndent=18, firstLineIndent=-18)
CAP = ParagraphStyle("cap", parent=styles["Normal"], fontName="Times-Bold",
                     fontSize=9.5, leading=12, spaceBefore=6, spaceAfter=3,
                     keepWithNext=1)
CELL = ParagraphStyle("cell", parent=styles["Normal"], fontName="Times-Roman",
                      fontSize=9, leading=11)
CELLH = ParagraphStyle("cellh", parent=CELL, fontName="Times-Bold")
EQ = ParagraphStyle("eq", parent=styles["Normal"], fontName="Times-Italic",
                    fontSize=11, leading=15, alignment=TA_CENTER, spaceBefore=4,
                    spaceAfter=9)
FIGCAP = ParagraphStyle("figcap", parent=styles["Normal"], fontName="Times-Roman",
                        fontSize=9.5, leading=12, alignment=TA_LEFT, spaceBefore=3,
                        spaceAfter=10)

story = []
def P(t, s=BODY): story.append(Paragraph(t, s))
def S(h=6): story.append(Spacer(1, h))
import os as _os
# Portable figure directory: env override, else ../experiments/outputs next to this
# file, else the cloud-session path. First existing wins.
_HERE = _os.path.dirname(_os.path.abspath(__file__))
FIGDIR = next((p for p in [
    _os.environ.get("ATLAS_OUTPUTS", ""),
    _os.path.join(_HERE, "..", "experiments", "outputs"),
    _os.path.join(_HERE, "gpu-atlas", "outputs"),
    "/home/claude/gpu-atlas/outputs",
] if p and _os.path.isdir(p)), _os.path.join(_HERE, "..", "experiments", "outputs"))
def EQN(t): story.append(Paragraph(t, EQ))
def EQIMG(name, w=4.5):
    from reportlab.lib.utils import ImageReader
    path = _os.path.join(FIGDIR, "%s.png" % name)
    ir = ImageReader(path); iw, ih = ir.getSize()
    width = w*inch; height = width*ih/iw
    img = Image(path, width=width, height=height); img.hAlign = "CENTER"
    story.append(Spacer(1, 3)); story.append(img); story.append(Spacer(1, 8))
def FIG(path, w=5.4):
    from reportlab.lib.utils import ImageReader
    path = _os.path.join(FIGDIR, _os.path.basename(path))
    ir = ImageReader(path); iw, ih = ir.getSize()
    width = w*inch; height = width*ih/iw
    story.append(Image(path, width=width, height=height))

# ---------------- Title block ----------------
P("A Living, Reproducible Performance-Per-Dollar Atlas for Cloud "
  "Graphics Processing Units: An Open Framework Using Public Benchmark "
  "Results and Cloud Pricing Interfaces", TITLE)
P("<b>Sarthak Saptarshi Bandopadhyay</b>", AUTH)
P("Independent Researcher, Irving, Texas, United States", AUTH)
P("ORCID: https://orcid.org/0009-0002-4140-8144", AUTH)
S(4)
P("<b>Akhilesh Rai</b> (Corresponding author)", AUTH)
P("Independent Researcher, Pune, India", AUTH)
P("ORCID: https://orcid.org/0009-0009-3433-4758", AUTH)
P("Corresponding author e-mail: akhil_rai@outlook.com", AUTH)

# ---------------- Abstract ----------------
P("ABSTRACT", ABSHEAD)
P("Cloud graphics processing units power contemporary machine learning, yet "
  "engineers must choose among providers whose hardware, pricing, and tooling "
  "differ substantially. Existing comparative studies summarize these "
  "differences narratively and report performance figures drawn from secondary "
  "sources, which cannot be reproduced or refreshed as prices and hardware "
  "evolve. This paper proposes a living, reproducible performance-per-dollar "
  "atlas for cloud graphics processing units, assembled from public, "
  "non-licensed data: open MLCommons benchmark results and the official pricing "
  "interfaces of the major cloud providers. The framework joins per-workload "
  "performance to on-demand and "
  "preemptible pricing, models the effective cost of interruption-prone "
  "instances, extends the analysis to inference serving and carbon-adjusted "
  "cost, and replaces subjective scoring with transparent, data-driven "
  "decision rules. We instantiate the framework on a nine-instance, "
  "three-provider public snapshot and release a runnable pipeline, so the atlas "
  "can be re-executed to remain current and audited line by line.", ABST)
P("<b>KEYWORDS</b>", ABST)
P("Cloud Computing, Graphics Processing Units, Machine Learning, Performance "
  "Benchmarking, Performance Per Dollar, Spot Instances, Reproducibility, "
  "Cloud Economics, Carbon-Aware Computing, Machine Learning Operations", ABST)

# ---------------- 1. Introduction ----------------
P("INTRODUCTION", H1)
P("The computational demand of machine learning has grown at a pace that far "
  "outstrips the historical improvement of general-purpose processors, with "
  "the training compute of landmark models roughly doubling every few months "
  "during the deep learning era (Sevilla et al., 2022; Thompson et al., 2020). "
  "Graphics processing units have become the dominant substrate for this "
  "workload because their massively parallel architecture maps naturally onto "
  "the dense linear algebra at the heart of neural network training and "
  "inference (Luo et al., 2024). Few organizations, however, can justify the "
  "capital expense and operational burden of owning large accelerator fleets, "
  "and as a consequence most practitioners rent graphics processing units on "
  "demand from cloud providers (Armbrust et al., 2010). The three largest "
  "providers each expose a wide catalog of accelerator families, virtual "
  "machine shapes, interconnect fabrics, pricing modes, and managed machine "
  "learning services, and the differences among them bear directly on how much "
  "a training run costs and how quickly it completes.", BODY0)
P("Choosing well is therefore an economic decision as much as a technical one. "
  "The quantity that practitioners ultimately care about is not raw throughput "
  "but throughput obtained per unit of money and, increasingly, per unit of "
  "carbon. Yet this quantity is remarkably difficult to pin down. Performance "
  "depends on the specific workload, the numerical precision, the batch size, "
  "the degree of parallelism, and the maturity of the software stack; price "
  "depends on the provider, the region, the commitment term, and whether the "
  "instance is interruptible; and both move continuously as new hardware is "
  "released and as providers adjust their rate cards. A comparison captured as "
  "a static table is therefore out of date almost as soon as it is published.")
P("Recent comparative studies illustrate this tension. For example, Ahuja et "
  "al. (2026) provide a thorough catalog of accelerator families, virtual "
  "machine shapes, pricing modes, and managed services across the three major "
  "providers, and offer sensible qualitative guidance for practitioners. Their "
  "performance analysis, however, reuses benchmark figures reported elsewhere, "
  "collapses performance per dollar to a single scalar for one multi-accelerator "
  "instance, and fixes prices at a particular moment without releasing the code "
  "or data needed to refresh the result. The reader is left unable to reproduce the numbers, to "
  "check them against a particular workload, or to update them when the market "
  "changes. This is precisely the kind of secondary, non-auditable synthesis "
  "that the broader push toward reproducible machine learning research seeks to "
  "replace (Pineau et al., 2021).")
P("This paper argues that the comparison can and should be rebuilt as a "
  "reproducible, continuously refreshable artifact. We propose a living "
  "performance-per-dollar atlas for cloud graphics processing units that is "
  "assembled entirely from publicly available, non-licensed data: the open "
  "benchmark results published by the MLCommons consortium through its MLPerf "
  "training and inference suites (Mattson et al., 2020; Reddi et al., 2020), "
  "and the official, programmatic pricing interfaces that every major cloud "
  "provider publishes without charge. The central contribution is methodological "
  "rather than a one-off ranking: we define a data model that joins per-workload "
  "performance to live pricing, a metric vocabulary that distinguishes training "
  "from inference economics, an effective-cost model for interruption-prone "
  "instances, a carbon-adjusted extension, and a transparent decision procedure "
  "that replaces subjective scoring. Because every input is public and every "
  "step is scripted, the atlas can be re-executed to stay current and can be "
  "audited line by line.")
P("The work is organized around three research questions. The first asks whether "
  "a per-workload, feasibility-aware performance-per-dollar comparison across "
  "providers can be assembled entirely from public, non-licensed inputs and "
  "regenerated on demand. The second asks whether the effective cost of "
  "interruption-prone instances can be modeled in closed form accurately enough "
  "for planning, and validated without proprietary preemption logs. The third "
  "asks whether a transparent decision procedure, constrained by feasibility and "
  "checked against simple baselines, yields stable and auditable recommendations. "
  "The remainder of the paper addresses these in turn.", BODY0)
P("The remainder of the paper is organized as follows. The next section reviews "
  "the landscape of cloud graphics processing unit offerings, the state of "
  "machine learning benchmarking, and energy and carbon accounting, and "
  "articulates the research gap. The methodology section presents the design "
  "goals, the public data sources, the join schema, the performance-per-dollar "
  "and effective-cost formulations, and the reproducibility machinery. A worked "
  "empirical snapshot then demonstrates how the framework is applied. The "
  "discussion considers implications for practitioners and threats to validity, "
  "and the final section concludes and outlines future work.")

# ---------------- 2. Background ----------------
P("BACKGROUND AND RELATED WORK", H1)

P("Cloud Graphics Processing Unit Offerings and Pricing Models", H2)
P("Cloud providers expose accelerators through families of virtual machines "
  "that pair one or more graphics processing units with host processors, "
  "memory, storage, and a network fabric. Across providers the underlying "
  "silicon is largely common, spanning inference-oriented parts with modest "
  "memory, through data-center training parts such as the Ampere and Hopper "
  "generations, to the newest high-bandwidth designs. What differs is the "
  "surrounding system: the host-to-device and device-to-device interconnect, "
  "which strongly influences the efficiency of multi-accelerator training (Li "
  "et al., 2020); the availability of high-speed cluster fabrics for scaling "
  "beyond a single node (Narayanan et al., 2021); and the managed services that "
  "wrap provisioning, orchestration, and deployment.", BODY0)
P("Pricing is layered. On-demand rates offer maximum flexibility at the highest "
  "unit cost. Committed-use or reserved contracts trade flexibility for "
  "discounts over one to three years. Preemptible, or spot, instances offer the "
  "steepest discounts, often a majority reduction relative to on-demand, in "
  "exchange for the provider's right to reclaim the capacity with little notice "
  "(Thorpe et al., 2023). These modes interact with workload structure in "
  "non-obvious ways: a long training run on a cheap but volatile instance may "
  "cost more in practice than a dearer stable instance once the overhead of "
  "checkpointing and recomputation after interruption is included (Duan et al., "
  "2024). The economic literature on cloud infrastructure has long noted that "
  "advertised unit prices are a weak proxy for delivered cost once utilization, "
  "variability, and failure are taken into account (Armbrust et al., 2010; "
  "Barroso et al., 2018).")

P("Benchmarking Machine Learning Systems", H2)
P("Fair comparison of machine learning systems is hard because the same model "
  "can be trained in many mathematically non-equivalent ways, because time to a "
  "target accuracy is stochastic, and because hardware and software stacks "
  "differ so widely that a single binary cannot be run everywhere (Mattson et "
  "al., 2020). The MLCommons consortium addressed these difficulties with "
  "MLPerf, a suite that fixes reference models, datasets, and quality targets "
  "and reports time to train for a defined set of tasks, including image "
  "classification (He et al., 2016), object detection, language representation "
  "(Devlin et al., 2019), recommendation, and large language model pre-training, "
  "the last building on the transformer architecture (Vaswani et al., 2017), as "
  "consolidated by Mattson et al. (2020). Its companion "
  "inference suite standardizes serving scenarios and reports throughput and "
  "latency under defined query patterns (Reddi et al., 2020). Crucially for the "
  "present work, MLCommons publishes every validated submission, together with "
  "the full system description, as open data. These submissions constitute a "
  "large, vendor-contributed, architecturally neutral record of accelerator "
  "performance across generations and workloads, and they are released without "
  "a restrictive license.", BODY0)
P("Benchmarking at the device level complements these system results. "
  "Microarchitectural studies dissect the latency and throughput of individual "
  "accelerator generations and expose the behavior of tensor cores and reduced "
  "precision formats, which helps explain why performance per dollar varies so "
  "strongly with workload and precision (Luo et al., 2024). Workload "
  "characterization from production clusters, meanwhile, shows that realized "
  "utilization is often far below peak because of queuing, locality "
  "constraints, and failures, which means that headline performance figures "
  "overstate the value an average job extracts (Jeon et al., 2019; Weng et al., "
  "2022). A credible economic comparison must therefore be explicit about the "
  "workload and the operating point it assumes.")

P("Energy, Carbon, and Sustainability", H2)
P("The energy and carbon cost of machine learning has moved from a peripheral "
  "concern to a first-order design consideration. Early analyses drew attention "
  "to the substantial energy footprint of training large natural language "
  "models (Strubell et al., 2019), and subsequent work refined these estimates "
  "by accounting for hardware efficiency, data-center overhead, and the energy "
  "mix of the grid supplying a given region (Henderson et al., 2020; Patterson "
  "et al., 2021). Two findings are directly relevant to a cost atlas. First, the "
  "carbon intensity of the same computation can vary several-fold depending on "
  "the region and even the time of day at which it runs, because the marginal "
  "generation on the grid changes (Dodge et al., 2022). Second, the trajectory "
  "of aggregate emissions depends heavily on the adoption of efficient "
  "hardware, efficient models, and clean regions, so transparent reporting is a "
  "prerequisite for improvement (Patterson et al., 2022; Wu et al., 2022). "
  "Because cloud providers publish the region in which an instance runs and "
  "because grid carbon intensity data are available, a pricing atlas can be "
  "extended into a carbon-adjusted cost atlas without any proprietary input "
  "(Luccioni et al., 2023).", BODY0)

P("Machine Learning Operations and the Total Cost of Ownership", H2)
P("Infrastructure cost is only one component of the total cost of operating a "
  "machine learning system. A large body of practice, consolidated under the "
  "banner of machine learning operations, stresses that the surrounding "
  "pipeline of data validation, continuous integration and delivery, "
  "deployment, monitoring, and retraining accounts for the majority of the "
  "engineering effort and risk in production systems (Kreuzberger et al., 2023; "
  "Sculley et al., 2015). Providers differentiate themselves not only on "
  "accelerator price and performance but on the maturity of these managed "
  "services. While the present framework focuses on the measurable "
  "price-performance of the accelerator layer, it is designed to sit alongside "
  "qualitative operations criteria rather than to replace them, and the "
  "discussion returns to this point.", BODY0)

P("Prior Comparative Studies and Their Reproducibility Shortfall", H2)
P("A recurring genre of practitioner-oriented research surveys the graphics "
  "processing unit offerings of the major providers and distills them into "
  "guidance. These studies are useful as catalogs and as sources of qualitative "
  "intuition, and they often include a cost comparison and a scored decision "
  "matrix, as exemplified by the recent comparison of Ahuja et al. (2026). "
  "Three limitations recur. First, their performance numbers are "
  "secondary, lifted from published benchmark rounds or from other papers "
  "without an accompanying extraction method, so a reader cannot trace a figure "
  "to its origin. Second, performance per dollar is usually reported as one "
  "scalar for a single multi-accelerator instance on an unnamed workload, which "
  "hides the strong dependence of cost-effectiveness on the task, the "
  "precision, and the scale. Third, prices are frozen at the moment of writing "
  "and no code or data is released, so the comparison cannot be refreshed when "
  "the market moves, which in this domain happens within months. The "
  "consequence is that such comparisons age quickly and cannot be independently "
  "verified, the same weaknesses that motivated the wider movement toward "
  "reproducible and artifact-centered empirical research (Pineau et al., 2021). "
  "The performance variability observed even within a single provider's fleet "
  "compounds the problem, because a one-time measurement may not generalize "
  "across regions or time (Iosup et al., 2011).", BODY0)

P("Research Gap", H2)
P("Taken together, the literature offers three things the current generation of "
  "comparative cloud graphics processing unit studies does not combine: an "
  "open, vendor-neutral record of per-workload performance; free, programmatic "
  "access to current prices across providers, regions, and purchasing modes; "
  "and a mature understanding that delivered cost depends on interruption, "
  "utilization, and carbon, not on advertised unit price alone. The gap, then, "
  "is not a missing measurement but a missing method: there is no open, "
  "reproducible pipeline that joins these public sources into a per-workload, "
  "per-precision, interruption-aware, carbon-aware performance-per-dollar "
  "comparison that can be re-executed as the market evolves. This paper sets "
  "out to fill that gap.", BODY0)

# ---------------- 3. Methodology ----------------
P("METHODOLOGY: AN OPEN PERFORMANCE-PER-DOLLAR ATLAS", H1)
P("The framework is a short pipeline over public inputs, shown in Figure 1. "
  "Published benchmark results, provider pricing, and grid carbon intensity are "
  "normalized to a common accelerator ontology, joined on the canonical "
  "accelerator, filtered through a feasibility gate, and passed to the metric "
  "layer that implements Equations 1 through 5; the outputs are the tables, "
  "figures, and the feasibility-filtered decision with its baselines. Every "
  "stage is scripted, so the whole atlas regenerates on re-execution.", BODY0)
FIG("/home/claude/gpu-atlas/outputs/fig6_architecture.png", 5.4)
P("Figure 1. Architecture of the atlas pipeline, from public inputs through "
  "normalization and the feasibility-gated join to the metric and output layers.",
  FIGCAP)

P("Design Goals", H2)
P("The framework is shaped by five goals. First, every input must be publicly "
  "available and free of licensing restrictions, so that any reader can obtain "
  "the same data. Second, the analysis must be per workload and per operating "
  "point rather than a single aggregate, because performance per dollar is not "
  "a property of an accelerator in the abstract but of an accelerator running a "
  "particular model at a particular precision and scale. Third, the cost model "
  "must reflect delivered cost, including the effect of preemption on "
  "interruptible instances. Fourth, the pipeline must be automated end to end, "
  "so that refreshing the atlas is a matter of re-execution rather than manual "
  "recompilation. Fifth, the decision layer must be transparent, exposing its "
  "weights and assumptions so that a practitioner can re-weight the analysis for "
  "their own priorities rather than inheriting the authors' judgment.", BODY0)

P("Public, Non-Licensed Data Sources", H2)
P("The framework draws on three categories of open data. The first is "
  "performance: the validated results of the MLPerf training and inference "
  "rounds, which MLCommons publishes as structured files covering the benchmark "
  "task, the submitting organization, the complete system description "
  "(accelerator model and count, host configuration, and software stack), and "
  "the headline result, namely time to train for training and throughput under "
  "each serving scenario for inference (Mattson et al., 2020; Reddi et al., "
  "2020). The second is price: the official pricing interfaces that each major "
  "provider publishes without charge, which expose on-demand, committed-use, "
  "and historical spot or preemptible rates for each instance type and region. "
  "The third is carbon: openly available grid carbon-intensity data, which "
  "report the emissions per unit of electrical energy for a region, optionally "
  "resolved by time (Dodge et al., 2022). No proprietary benchmark, no paid "
  "market-intelligence feed, and no scraped or licensed dataset is required.", BODY0)
P("A practical obstacle is that the three providers describe the same "
  "accelerator in different vocabularies, and that benchmark submissions name "
  "systems in yet another way. The framework therefore maintains an open "
  "normalization layer: a mapping from each provider's instance identifier to a "
  "canonical tuple of accelerator model, accelerator count, host class, and "
  "interconnect, and a second mapping from benchmark system descriptions to the "
  "same canonical tuple. This normalization is the one component that requires "
  "curation, and exposing it openly is itself a contribution, because it is the "
  "join key on which all subsequent analysis depends.")

P("Public Data Interfaces and Interruption-Rate Estimation", H2)
P("The pricing interfaces differ across providers, and the framework documents "
  "the exact public endpoint used for each so that a reader can reproduce the "
  "snapshot. Amazon Web Services exposes on-demand rates through its public price "
  "list and historical spot prices through the Elastic Compute Cloud "
  "DescribeSpotPriceHistory operation; it publishes spot price history but not a "
  "direct preemption probability. Google Cloud exposes on-demand and preemptible, "
  "or spot, rates through the Cloud Billing Catalog interface. Microsoft Azure "
  "exposes on-demand and spot rates through the Retail Prices interface. An "
  "important clarification, which corrects a looser earlier statement, is that "
  "these interfaces reliably provide prices, and in the case of Amazon Web "
  "Services a spot price history, but they do not uniformly publish full "
  "historical preemption logs. The interruption rate (the parameter lambda in "
  "Equation 2) is therefore treated as an explicit, documented parameter rather "
  "than a "
  "quantity read directly from an interface. Where a provider exposes spot price "
  "history, the volatility and frequency of large price movements serve as a "
  "proxy from which it can be estimated; elsewhere it is set from the "
  "provider's published interruption guidance or swept across a plausible range, "
  "and the sensitivity of the result to that choice is reported. Making this "
  "assumption visible is itself part of the reproducibility contribution.", BODY0)

P("Data Model and Join Schema", H2)
P("The core of the framework is a relational join. Let a performance record be "
  "a tuple comprising a benchmark task, a numerical precision, an accelerator "
  "model, an accelerator count, and a performance value expressed as time to "
  "train or as throughput. Let a price record be a tuple comprising an "
  "accelerator model, an accelerator count, a provider, a region, a purchasing "
  "mode, and an hourly rate. The two are joined on the canonical accelerator "
  "model and count. The result is an enriched record that associates, for a "
  "given workload and operating point, a measured performance with a current "
  "price under each provider, region, and purchasing mode for which both sides "
  "of the join exist. Where a provider offers an accelerator for which no public "
  "benchmark submission exists, the framework records the absence explicitly "
  "rather than imputing a value, which keeps the atlas honest about coverage.", BODY0)

P("The Performance-Per-Dollar Metric", H2)
P("For a training workload the natural figure of merit is work completed per "
  "dollar. If a benchmark reports a time to train of t hours on a system whose "
  "hourly rate is c, then the cost of one training run is the product of t and "
  "c, and the performance per dollar is the reciprocal of that product, "
  "optionally normalized to a reference system so that values are comparable "
  "across workloads. Because both t and c are specific to the workload, the "
  "precision, and the operating point, the metric is reported as a matrix "
  "indexed by workload and system rather than as a single number. This directly "
  "remedies the practice of collapsing performance per dollar to one scalar for "
  "one instance size, which obscures the fact that the most cost-effective "
  "accelerator for image classification need not be the most cost-effective for "
  "large language model pre-training (Hoffmann et al., 2022; Kaplan et al., "
  "2020). Formally, for workload w on system s with time to train t(w, s) and "
  "hourly price c(s), the cost of a run and the performance per dollar are", BODY0)
EQIMG("eq1", 5.0)
P("where R(w, s) is the delivered throughput of the system on the workload, so "
  "that performance per dollar is reported as a matrix indexed by workload and "
  "system rather than as a single scalar.", BODY0)

P("An Effective-Cost Model for Preemptible Instances", H2)
P("Advertised spot discounts overstate the saving actually realized on a "
  "long-running job, because an interruption forces the job to resume from its "
  "last checkpoint, discarding the work done since. The framework models this "
  "explicitly. Consider a job that would take t hours on a stable instance and "
  "that checkpoints every k hours. If the instance is reclaimed at an average "
  "rate derived from public spot history, the expected wasted work per "
  "interruption is on the order of half a checkpoint interval, and the expected "
  "number of interruptions grows with the job's wall-clock duration. The "
  "effective cost is then the spot rate multiplied by the expected total "
  "occupied time, which comprises the useful time, the recomputation time, and "
  "the checkpointing overhead. Writing the baseline time as t, the checkpoint "
  "interval as k, and with the checkpoint write overhead, the restart latency, "
  "and the interruption rate per hour as parameters, the effective cost is", BODY0)
EQIMG("eq2", 5.1)
P("Equation 2 is a first-order approximation: it accounts for the expected wasted "
  "work and restart penalty but uses the baseline useful time rather than the "
  "full stochastic elapsed time, so it is validated in the worked example against "
  "a seeded Monte Carlo simulation that models interruptions on the elapsed "
  "timeline. Minimizing the overhead terms over the checkpoint interval gives the "
  "closed-form optimum shown in Equation 2, which the pipeline "
  "uses to report the lowest effective cost for each system. This reproduces the "
  "central insight of resilient spot training systems, namely that there is an "
  "interior optimum that balances checkpoint overhead against recomputation loss "
  "(Duan et al., 2024; Thorpe et al., 2023). Because public spot-price histories "
  "are available through the pricing interfaces, the interruption rate that "
  "drives this model is an open input rather than an assumption.", BODY0)

P("Inference-Serving Economics", H2)
P("Training economics dominate most comparative studies, but for many deployed "
  "systems the recurring cost of inference is larger over the lifetime of a "
  "model. The framework treats inference as a first-class case using the open "
  "MLPerf inference results, which report sustained throughput under serving "
  "scenarios together with latency constraints (Reddi et al., 2020). Because "
  "throughput is reported in queries per second, queries per dollar is the "
  "throughput times the 3,600 seconds in an hour divided by the hourly price, and "
  "the cost per million queries follows directly; pairing this with a latency "
  "ordering yields a cost-latency frontier on which each accelerator occupies a "
  "point. Where a genuine latency guarantee is needed, the scenario-specific "
  "MLPerf Inference latency results must be used rather than the ordering proxy. "
  "Smaller, inference-oriented accelerators "
  "frequently dominate this frontier for latency-tolerant batch serving, "
  "whereas the largest accelerators justify their price only when strict "
  "latency or large model size demands them. Representing inference as a "
  "frontier rather than a single recommendation lets a practitioner locate the "
  "cheapest accelerator that still meets their latency budget. The same cost "
  "basis extends to serverless graphics processing unit inference, where billing "
  "is per request rather than per hour and cold-start latency becomes part of "
  "the budget (Jonas et al., 2019).", BODY0)
EQIMG("eq3", 4.7)

P("Carbon-Adjusted Cost", H2)
P("Because every price record carries a region, and because regional grid "
  "carbon intensity is openly published, the framework computes a carbon figure "
  "alongside the monetary one. The energy of a training run is approximated from "
  "the accelerator power envelope, the system overhead, and the measured run "
  "time, and the emissions follow by multiplying energy by the region's carbon "
  "intensity at the time of execution (Dodge et al., 2022; Patterson et al., "
  "2021). The same join that produces a price under every region therefore "
  "produces emissions under every region, allowing the atlas to surface the "
  "common situation in which the cheapest region and the cleanest region differ, "
  "and to quantify the monetary premium of choosing the cleaner option (Patterson "
  "et al., 2022; Wu et al., 2022). This turns sustainability from a qualitative "
  "footnote into a measured axis of the comparison. With per-accelerator power "
  "P<sub>acc</sub>, accelerator count n, host overhead P<sub>host</sub>, power "
  "usage effectiveness, run time t, and regional grid intensity I(g), the "
  "emissions of a run are", BODY0)
EQIMG("eq4", 5.0)
P("The host overhead is not uniform: it is modeled as a fixed per-node term plus "
  "a per-accelerator share, so an eight-way node carries more host power than a "
  "single-accelerator one. Because the power envelope, the utilization, and the "
  "power usage effectiveness are all uncertain, the result is reported as an "
  "estimated operational emission with a sensitivity band obtained by sweeping "
  "these parameters rather than as a single exact figure, and the region and its "
  "intensity source are recorded with each value.", BODY0)

P("A Transparent, Data-Driven Decision Layer", H2)
P("Comparative studies often conclude with a scored decision matrix in which "
  "each provider receives an integer rating on each criterion. Such scores are "
  "useful as a summary but opaque in origin. The framework replaces them with a "
  "procedure whose inputs are the modeled quantities defined above, and which "
  "ranks only the systems that pass the feasibility gate, so a system that cannot "
  "run the workload is never recommended however cheap it appears. Each candidate "
  "is described by a vector of normalized metrics, for example training "
  "performance per dollar on a chosen workload, inference throughput per dollar, "
  "effective spot cost, and estimated carbon. The practitioner supplies a weight "
  "vector, and the framework returns a ranked recommendation together with its "
  "stability, measured as the share of perturbed weight draws under which each "
  "system stays top-ranked, and against three baselines, a cost-only, a "
  "performance-only, and an on-demand-only ranking, which bracket the weighted "
  "result. Qualitative operations criteria, "
  "such as the maturity of a provider's managed pipeline and the quality of its "
  "documentation, are retained as explicit, separately reported factors rather "
  "than being folded silently into a single number (Kreuzberger et al., 2023). "
  "Concretely, each metric m<sub>i</sub> is min-max normalized so that larger is "
  "better, cost-like metrics are inverted, and the overall score is a weighted "
  "sum under practitioner-supplied weights w<sub>i</sub>", BODY0)
EQIMG("eq5", 4.6)
P("The result is a decision that can be inspected, re-weighted, and contested "
  "rather than merely accepted.", BODY0)

P("Validation Strategy", H2)
P("A framework that claims reproducibility must say how it can be checked. "
  "Three complementary validations are proposed. The first is internal "
  "consistency: because several benchmark submissions often exist for the same "
  "accelerator and workload across rounds, the observed spread among them bounds "
  "the performance input and is reported as a range rather than a single point. "
  "This spread reflects heterogeneous hardware and software configurations and is "
  "not treated as a statistical confidence interval, which the submissions do not "
  "support. The second "
  "is price verification: a snapshot taken from a provider's pricing interface "
  "can be cross-checked against the same provider's public calculator at the "
  "same timestamp, and divergences flagged. The third is a small-scale "
  "empirical check of the effective-cost model: a modest training job run on "
  "genuinely preemptible capacity, with interruptions logged, allows the "
  "modeled effective cost to be compared against the realized cost, in the "
  "spirit of the resilient spot-training systems whose behavior the model is "
  "meant to approximate (Duan et al., 2024; Thorpe et al., 2023). None of these "
  "checks requires proprietary data, and each strengthens the claim that the "
  "atlas reflects reality rather than a convenient abstraction. Reporting this "
  "observed range also distinguishes the approach from point-estimate comparisons, "
  "which present stochastic benchmark outcomes as though they were deterministic "
  "(Mattson et al., 2020).", BODY0)

P("Reproducibility and Automation", H2)
P("The entire pipeline is designed to be re-executed. Acquisition scripts pull "
  "the latest public benchmark release and query the providers' pricing "
  "interfaces; a normalization step applies the open accelerator mapping; the "
  "join produces the enriched records; and reporting scripts emit the "
  "per-workload matrices, the spot effective-cost curves, the inference "
  "frontiers, and the carbon-adjusted tables. Each released version of the "
  "atlas is stamped with the benchmark round and the date of the price "
  "snapshot, so that any figure can be traced to the exact inputs that produced "
  "it. This design follows the reproducibility practices increasingly expected "
  "of empirical machine learning research, in which the artifact, not only the "
  "paper, is the unit of contribution (Pineau et al., 2021). Because no input "
  "is licensed, a third party can rerun the pipeline independently and obtain "
  "the same result, which is the property that distinguishes a living atlas from "
  "a static table.", BODY0)

# ---------------- 4. Illustrative analysis ----------------
P("WORKED EXAMPLE: A PUBLIC-DATA ATLAS SNAPSHOT", H1)
P("This section instantiates the framework over a nine-instance snapshot "
  "spanning three providers and the T4 through H100 generations. Two points of "
  "method must be stated plainly. First, each time to train is scaled from a "
  "reference throughput using Equation 1. For the H100 and A100, which appear in "
  "the public benchmark record, the reference throughput is a <b>measured MLPerf "
  "anchor</b>: the relative A100-to-H100 rate of 0.33 comes from real "
  "time-to-train for the language-representation benchmark (a 64-accelerator A100 "
  "run at 2.64 minutes against a 64-accelerator H100 run at 0.88 minutes in the "
  "public MLCommons Training version 4.0 and 4.1 result repositories), and the "
  "H100 anchors a measured eight-accelerator run. The small inference-oriented "
  "accelerators (T4, L4, A10G) are not submitted to MLPerf Training, so their "
  "training rates remain modeled estimates, labeled as such in the data files. "
  "The released extraction script reproduces the anchors from the public result "
  "logs. Second, the prices are a dated public list and spot snapshot "
  "collected on 1 February 2025; this snapshot is retained as a historical "
  "baseline, and the pipeline is designed to refresh it from the interfaces "
  "documented above, newer rounds such as MLPerf Training version 6.1 included. "
  "The purpose is a complete, reproducible computation that others can rerun and "
  "update, not a definitive ranking.", BODY0)
P("Feasibility gating and the missing-data policy", H2)
P("A performance number is reported only for a workload and system that can "
  "actually run it. Feasibility is decided by aggregate accelerator memory: a "
  "workload declares a minimum, and a system qualifies only if its accelerator "
  "count times per-accelerator memory meets that minimum. The reference "
  "large-language-model pre-training task requires at least 320 gigabytes of "
  "aggregate accelerator memory, so the four single-accelerator instances (16 to "
  "24 gigabytes) cannot run it and their cells are left blank rather than filled "
  "with a scaled number. The image-classification training task fits on a single "
  "accelerator and is reported for every system. More generally, the atlas never "
  "imputes a value for a combination it cannot support or for which no public "
  "input exists; absence is recorded as absence.", BODY0)

def _mk(headers, rows, colw, captext):
    data = [[Paragraph(h, CELLH) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), CELL) for c in r])
    tb = Table(data, colWidths=[w*inch for w in colw], repeatRows=1)
    tb.setStyle(TableStyle([
        ("GRID", (0,0), (-1,-1), 0.4, colors.grey),
        ("BACKGROUND", (0,0), (-1,0), colors.whitesmoke),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("LEFTPADDING", (0,0), (-1,-1), 3), ("RIGHTPADDING", (0,0), (-1,-1), 3),
        ("TOPPADDING", (0,0), (-1,-1), 2.5), ("BOTTOMPADDING", (0,0), (-1,-1), 2.5),
    ]))
    story.append(Paragraph(captext, CAP)); story.append(tb); S(8)

P("Training economics", H2)
_mk(["Provider", "Instance (accel. × n)", "Time to<br/>train (h)",
     "On-demand<br/>($/h)", "Cost per<br/>run ($)", "Perf/$<br/>(norm.)",
     "Spot eff.<br/>cost ($)"],
    [["AWS", "g4dn.xlarge (T4×1)", "288.0", "0.526", "151", "0.68", "61"],
     ["AWS", "g5.xlarge (A10G×1)", "102.9", "1.006", "103", "1.00", "44"],
     ["AWS", "p4d.24xlarge (A100×8)", "6.2", "32.77", "205", "0.51", "78"],
     ["AWS", "p5.48xlarge (H100×8)", "2.0", "98.32", "197", "0.53", "74"],
     ["GCP", "g2-standard-4 (L4×1)", "130.9", "0.850", "111", "0.93", "42"],
     ["GCP", "a2-highgpu-8g (A100×8)", "6.2", "29.39", "184", "0.56", "59"],
     ["GCP", "a3-highgpu-8g (H100×8)", "2.0", "88.49", "177", "0.58", "67"],
     ["Azure", "NCasT4_v3 (T4×1)", "288.0", "0.530", "153", "0.68", "53"],
     ["Azure", "ND_H100_v5 (H100×8)", "2.0", "98.32", "197", "0.53", "81"]],
    [0.68, 1.49, 0.72, 0.74, 0.70, 0.62, 0.72],
    "Table 1. Image-classification training economics (modeled estimates; prices "
    "are the 1 February 2025 public snapshot). Feasible on every system.")
_mk(["Provider", "Instance (accel. × n)", "Time to<br/>train (h)",
     "On-demand<br/>($/h)", "Cost per<br/>run ($)", "Perf/$<br/>(norm.)",
     "Spot eff.<br/>cost ($)"],
    [["AWS", "p4d.24xlarge (A100×8)", "75.0", "32.77", "2,458", "0.86", "933"],
     ["AWS", "p5.48xlarge (H100×8)", "24.0", "98.32", "2,360", "0.90", "888"],
     ["GCP", "a2-highgpu-8g (A100×8)", "75.0", "29.39", "2,204", "0.96", "712"],
     ["GCP", "a3-highgpu-8g (H100×8)", "24.0", "88.49", "2,124", "1.00", "800"],
     ["Azure", "ND_H100_v5 (H100×8)", "24.0", "98.32", "2,360", "0.90", "970"]],
    [0.68, 1.49, 0.72, 0.74, 0.70, 0.62, 0.72],
    "Table 2. Large-language-model pre-training economics (modeled estimates). "
    "The four single-accelerator instances are infeasible (aggregate memory 16 to "
    "24 GB below the 320 GB requirement) and are omitted rather than scaled.")
P("The two tables make the central point that a single performance-per-dollar "
  "scalar is misleading: the cost-effective choice depends on the workload. For "
  "image-classification training, which fits on one accelerator, the "
  "single-accelerator A10G and L4 instances lead on performance per dollar and "
  "are genuinely feasible choices; for the memory-bound pre-training task, only "
  "the eight-accelerator systems qualify at all, and among them the cheaper GCP "
  "instances lead on cost-effectiveness, with the measured MLPerf anchors placing "
  "the GCP H100 system first and the GCP A100 system close behind, while every "
  "eight-way system finishes within a day. Figure 2 "
  "visualizes the image-classification performance per dollar, and Figure 3 "
  "shows how effective spot cost varies with the checkpoint interval.", BODY0)
FIG("/home/claude/gpu-atlas/outputs/fig1_ppd_train.png", 5.2)
P("Figure 2. Normalized image-classification training performance per dollar by "
  "instance, on-demand pricing (modeled estimates).", FIGCAP)
FIG("/home/claude/gpu-atlas/outputs/fig2_spot_cost.png", 5.2)
P("Figure 3. Effective spot cost per run against the checkpoint interval for "
  "three eight-way systems, with the analytic optimum marked.", FIGCAP)

P("Monte Carlo validation of the spot model", H2)
P("Because Equation 2 is a first-order approximation, it is validated against a "
  "stochastic simulation. For the reference twenty-four-hour job, interruptions "
  "are drawn as a Poisson process at the stated rate and simulated on the "
  "elapsed timeline, with each interruption discarding the work since the last "
  "checkpoint and adding the restart penalty, over twenty thousand trials under "
  "a fixed seed. The closed-form occupied time of 25.82 hours matches the "
  "simulation mean of 25.85 hours (standard deviation 1.04 hours) to within 0.14 "
  "percent, so the approximation is accurate for planning purposes while the "
  "simulation exposes the right-skewed tail that the closed form cannot. A "
  "useful by-product is the break-even spot discount: with these parameters the "
  "effective spot cost equals the on-demand cost when the spot price is about 93 "
  "percent of on-demand, so spot provisioning pays off once the discount exceeds "
  "roughly seven percent, independent of job length. Figure 4 shows the "
  "simulated distribution against the closed-form value.", BODY0)
FIG("/home/claude/gpu-atlas/outputs/fig3_mc_validation.png", 5.2)
P("Figure 4. Monte Carlo distribution of occupied wall-clock time for the "
  "reference job against the closed-form approximation (twenty thousand trials, "
  "fixed seed).", FIGCAP)

P("Inference economics", H2)
_mk(["Provider", "Instance", "Inference<br/>(M queries/$)",
     "Cost per 1M<br/>queries ($)", "Relative<br/>latency index"],
    [["AWS", "g4dn.xlarge (T4×1)", "34.2", "0.029", "20,000"],
     ["AWS", "g5.xlarge (A10G×1)", "39.4", "0.025", "7,143"],
     ["AWS", "p4d.24xlarge (A100×8)", "22.1", "0.045", "2,381"],
     ["AWS", "p5.48xlarge (H100×8)", "17.1", "0.058", "1,000"],
     ["GCP", "g2-standard-4 (L4×1)", "38.1", "0.026", "9,091"],
     ["GCP", "a2-highgpu-8g (A100×8)", "24.7", "0.040", "2,381"],
     ["GCP", "a3-highgpu-8g (H100×8)", "19.0", "0.053", "1,000"],
     ["Azure", "NCasT4_v3 (T4×1)", "34.0", "0.029", "20,000"],
     ["Azure", "ND_H100_v5 (H100×8)", "17.1", "0.058", "1,000"]],
    [0.68, 1.62, 1.35, 1.35, 1.25],
    "Table 3. Inference economics (representative serving scenario). Throughput "
    "per dollar is queries per second times 3,600 divided by the hourly price. "
    "The latency index is ordinal, not a measured millisecond value.")
P("Table 3 reverses the training picture for inference: the small, "
  "inference-oriented accelerators deliver the most queries per dollar, while the "
  "H100 systems earn their price only when strict latency or large model size "
  "demands them. The latency index is a relative ordinal derived from throughput "
  "and is used only to order systems on the horizontal axis of the frontier; it "
  "is not a measured request latency and makes no latency guarantee, for which "
  "scenario-specific MLPerf Inference latency results would be required. Figure 5 "
  "plots the frontier.", BODY0)
FIG("/home/claude/gpu-atlas/outputs/fig4_inference_pareto.png", 5.2)
P("Figure 5. Inference throughput per dollar against the relative latency index; "
  "points toward the upper left are preferable.", FIGCAP)

P("Carbon with sensitivity", H2)
_mk(["Provider", "Instance", "Central<br/>(kg CO2e)", "Sweep range<br/>(kg CO2e)",
     "Low-carbon<br/>region (kg)"],
    [["AWS", "g4dn.xlarge (T4×1)", "21.6", "19.5 - 24.9", "3.5"],
     ["AWS", "g5.xlarge (A10G×1)", "10.6", "9.2 - 12.6", "1.7"],
     ["AWS", "p4d.24xlarge (A100×8)", "7.7", "6.2 - 9.7", "1.2"],
     ["AWS", "p5.48xlarge (H100×8)", "4.1", "3.3 - 5.2", "0.7"],
     ["GCP", "g2-standard-4 (L4×1)", "11.5", "10.4 - 13.3", "1.6"],
     ["GCP", "a2-highgpu-8g (A100×8)", "8.9", "7.2 - 11.3", "1.2"],
     ["GCP", "a3-highgpu-8g (H100×8)", "4.8", "3.8 - 6.1", "0.7"],
     ["Azure", "NCasT4_v3 (T4×1)", "21.6", "19.5 - 24.9", "3.5"],
     ["Azure", "ND_H100_v5 (H100×8)", "4.1", "3.3 - 5.2", "0.7"]],
    [0.68, 1.62, 1.1, 1.45, 1.35],
    "Table 4. Estimated operational emissions per image-classification training "
    "run. The central estimate uses a power usage effectiveness of 1.10 and 85 "
    "percent utilization; the sweep range spans 1.05 to 1.20 and 70 to 100 "
    "percent. Host overhead scales with accelerator count.")
P("Carbon is reported as an estimated operational quantity with an explicit "
  "uncertainty band rather than a single number. Host overhead is modeled as a "
  "fixed per-node term plus a per-accelerator share rather than a uniform "
  "constant, and the sweep over power usage effectiveness and utilization gives "
  "the range shown. Two patterns survive the uncertainty: the fastest system is "
  "typically the cleanest per run, because a shorter run draws less energy, and "
  "moving the same job to a low-carbon region cuts emissions several-fold. "
  "Whether that move also carries little or no price premium depends on the "
  "regional rate card and must be verified against current prices rather than "
  "assumed. Figure 6 plots cost against emissions with the sensitivity band.", BODY0)
FIG("/home/claude/gpu-atlas/outputs/fig5_cost_carbon.png", 5.2)
P("Figure 6. Cost per run against estimated emissions per run with the "
  "sensitivity band (whiskers) and the low-carbon-region alternative (triangles).",
  FIGCAP)

P("Decision model, baselines, and rank stability", H2)
P("The decision rule of Equation 5 is applied only after the feasibility filter, "
  "so a system that cannot run the workload can never be recommended. For "
  "image-classification training under weights of 0.4 on training performance per "
  "dollar and 0.2 each on inference throughput per dollar, effective spot cost, "
  "and carbon, the full model selects the A10G instance. The baselines bracket "
  "this result: a cost-only ranking also selects the A10G, whereas a "
  "performance-only ranking selects the eight-way H100 system, and an "
  "on-demand-only cost ranking again selects the A10G. Crucially, because the "
  "winner is feasible for this workload, the result is not the cheap-but-"
  "infeasible artifact that an unfiltered ranking can produce. Rank stability was "
  "assessed by perturbing each weight uniformly by up to 0.1 over two thousand "
  "draws under a fixed seed; the A10G instance remained the top choice in one "
  "hundred percent of draws, indicating a robust recommendation for this "
  "cost-sensitive profile. The value of the procedure is that the weights, the "
  "baselines, and the stability are all explicit and reproducible, so a "
  "practitioner can re-weight for their own priorities and see the effect.", BODY0)

# ---------------- 5. Discussion ----------------
P("DISCUSSION", H1)
P("Implications for practitioners", H2)
P("The framework changes the unit of guidance from a recommendation to a "
  "reproducible instrument. An engineer choosing infrastructure for a specific "
  "model can query the atlas for that workload and that latency budget rather "
  "than relying on a generic ranking derived from a different task. Because the "
  "effective-cost model is explicit, teams can reason about whether their job is "
  "a good candidate for spot capacity, which depends on its duration, its "
  "checkpoint cost, and the volatility of the target region, rather than being "
  "told simply that spot is cheaper (Thorpe et al., 2023). Because the carbon "
  "layer is present, an organization with a sustainability commitment can see "
  "the monetary cost of meeting it, and where current prices confirm it, a "
  "cleaner region may carry little or no premium; that comparison is made against "
  "the live rate card rather than assumed (Dodge et al., 2022; Patterson et al., "
  "2022).", BODY0)
P("Beyond individual job selection, the atlas supports procurement and capacity "
  "planning. A team deciding between a one-year commitment and sustained "
  "on-demand use can read the break-even utilization directly from the "
  "purchasing-mode columns, and an organization budgeting a research programme "
  "can estimate the cost envelope of a planned set of training runs under "
  "several provider and region choices before committing. Because the figures "
  "are tied to dated, public inputs, they can be presented to finance and "
  "governance stakeholders as auditable estimates rather than as vendor claims, "
  "which is increasingly important as machine learning spending becomes a "
  "scrutinized line item (Patterson et al., 2022). The same transparency allows "
  "the analysis to be revisited on a schedule, so that a procurement decision "
  "can be revalidated when a new accelerator generation or a price change "
  "materially shifts the frontier.", BODY0)

P("Relationship to total cost of ownership", H2)
P("The atlas deliberately measures the accelerator layer, which is the part of "
  "the decision most amenable to open quantification. It does not attempt to "
  "score the developer experience, the breadth of a provider's managed services, "
  "or the organizational cost of migration, all of which are real and sometimes "
  "decisive (Kreuzberger et al., 2023; Sculley et al., 2015). Rather than hide "
  "these behind an integer rating, the framework keeps them as explicit "
  "qualitative factors reported alongside the measured ones, so that a reader "
  "can weigh a hard cost number against a soft operational judgment without the "
  "two being conflated.", BODY0)
P("Generalization to independent graphics processing unit clouds", H2)
P("Although the illustrative discussion centers on the three largest providers, "
  "nothing in the framework is specific to them. A growing number of "
  "independent graphics processing unit clouds publish their rate cards openly "
  "and, increasingly, contribute to public benchmark rounds. Because the join "
  "schema keys on canonical accelerators rather than on provider-specific "
  "constructs, such providers can be added simply by extending the "
  "normalization mapping and pointing the price-acquisition step at their public "
  "rates. This matters economically, because independent clouds frequently "
  "occupy a different region of the price-performance frontier than the "
  "hyperscalers and can dominate it for certain workloads. A comparison that "
  "omits them, as static hyperscaler-only surveys do, can therefore mislead on "
  "the very question practitioners most want answered, namely where the best "
  "value lies (Weng et al., 2022).", BODY0)

P("Threats to validity", H2)
P("Several limitations deserve emphasis. Benchmark coverage is uneven: not "
  "every accelerator a provider sells has a public submission for every "
  "workload, and the atlas marks these gaps rather than filling them, which "
  "means some cells are simply empty. Benchmark results are produced under "
  "optimized conditions and therefore represent an upper bound on the "
  "performance an average job will realize, a gap that production cluster "
  "studies show can be large (Jeon et al., 2019; Weng et al., 2022). Prices "
  "retrieved from public interfaces are list prices and do not capture "
  "negotiated enterprise discounts. The carbon estimate relies on an "
  "accelerator power envelope and a regional intensity figure, both of which "
  "are approximations (Henderson et al., 2020). None of these threats "
  "undermines the central claim, which is methodological: the framework makes "
  "its inputs, its assumptions, and its gaps visible and re-runnable, which is "
  "precisely what a static secondary synthesis cannot do.", BODY0)
P("Limitations and scope", H2)
P("Three limitations bound the claims. First, the reported performance figures "
  "are modeled estimates scaled from reference submissions, not measured runs on "
  "every system; they demonstrate the method and are clearly labeled as such, and "
  "replacing them with per-cell measured submissions is the first task the "
  "released pipeline supports. Second, the evaluation covers a single dated "
  "snapshot of nine instances and two training workloads; it is a demonstration "
  "rather than an exhaustive atlas, and broader coverage across more workloads, "
  "regions, and snapshots is left to the live repository. Third, committed-use "
  "and reserved pricing are not modeled here and are deferred, because a faithful "
  "treatment requires term, region, and utilization assumptions that the public "
  "snapshot does not fix. The normalization layer that maps provider instances "
  "and benchmark systems to canonical accelerators also requires ongoing curation "
  "as new hardware appears. Finally, the framework quantifies price and "
  "performance but cannot by itself resolve value judgments about how to weight "
  "cost against speed, sustainability, and operational convenience; it is "
  "designed to inform such judgments transparently, not to make them.", BODY0)

# ---------------- 6. Conclusion ----------------
P("CONCLUSION AND FUTURE WORK", H1)
P("Comparative studies of cloud graphics processing units perform a valuable "
  "cataloging function, but their performance and cost analysis is typically "
  "secondary, single-point, and static, and therefore cannot be reproduced or "
  "kept current. This paper proposed an alternative: a living, reproducible "
  "performance-per-dollar atlas built entirely from publicly available, "
  "non-licensed data, namely the open MLPerf benchmark results and the free "
  "pricing interfaces of the major providers, extended with open grid "
  "carbon-intensity data. The framework joins per-workload performance to live "
  "pricing, models the effective cost of interruption-prone instances, treats "
  "inference economics as a cost-latency frontier, adds a carbon-adjusted axis, "
  "and replaces subjective scoring with a transparent, re-weightable decision "
  "procedure. Its defining property is reproducibility: because every input is "
  "open and every step is scripted, the atlas can be re-executed by anyone and "
  "can be refreshed as the market moves.", BODY0)
P("Future work falls into three directions. The first is to populate and "
  "release the full atlas across the current benchmark rounds and provider "
  "catalogs, including independent graphics processing unit clouds whose public "
  "pricing increasingly reshapes the price-performance frontier. The second is "
  "to deepen the effective-cost model with empirically fitted interruption "
  "distributions per region and to validate it against real spot training runs "
  "(Duan et al., 2024). The third is to extend the carbon layer with "
  "time-resolved, marginal-emissions scheduling, closing the loop between "
  "where and when a workload runs and what it costs in both money and emissions "
  "(Dodge et al., 2022; Wu et al., 2022). Pursued together, these directions "
  "would turn a one-off comparison into a durable, community-maintained public "
  "instrument for cloud machine learning infrastructure decisions.")

# ---------------- References ----------------
P("REFERENCES", H1)
refs = [
"Ahuja, S. P., Golanakonda, M., &amp; Reddivari, S. (2026). A comparative study "
"of cloud GPU offerings for AI/ML engineers. International Journal of Cloud "
"Applications and Computing, 16(1), 1–15. "
"https://doi.org/10.4018/IJCAC.406737",

"Armbrust, M., Fox, A., Griffith, R., Joseph, A. D., Katz, R., Konwinski, A., "
"Lee, G., Patterson, D., Rabkin, A., Stoica, I., &amp; Zaharia, M. (2010). A view "
"of cloud computing. Communications of the Association for Computing Machinery, "
"53(4), 50–58. https://doi.org/10.1145/1721654.1721672",

"Barroso, L. A., Hölzle, U., &amp; Ranganathan, P. (2018). The datacenter as a "
"computer: Designing warehouse-scale machines (3rd ed.). Morgan and Claypool "
"Publishers. https://doi.org/10.2200/S00874ED3V01Y201809CAC046",

"Devlin, J., Chang, M.-W., Lee, K., &amp; Toutanova, K. (2019). BERT: "
"Pre-training of deep bidirectional transformers for language understanding. In "
"Proceedings of the 2019 Conference of the North American Chapter of the "
"Association for Computational Linguistics: Human Language Technologies (pp. "
"4171–4186). Association for Computational Linguistics. "
"https://doi.org/10.18653/v1/N19-1423",

"Dodge, J., Prewitt, T., Tachet des Combes, R., Odmark, E., Schwartz, R., "
"Strubell, E., Luccioni, A. S., Smith, N. A., DeCario, N., &amp; Buchanan, W. "
"(2022). Measuring the carbon intensity of artificial intelligence in cloud "
"instances. In Proceedings of the 2022 Association for Computing Machinery "
"Conference on Fairness, Accountability, and Transparency (pp. 1877–1894). "
"https://doi.org/10.1145/3531146.3533234",

"Duan, J., Song, Z., Miao, X., Xi, X., Lin, D., Xu, H., Zhang, M., &amp; Jia, Z. "
"(2024). Parcae: Proactive, liveput-optimized deep neural network training on "
"preemptible instances. In Proceedings of the 21st USENIX Symposium "
"on Networked Systems Design and Implementation (pp. 1121–1139). USENIX "
"Association.",

"He, K., Zhang, X., Ren, S., &amp; Sun, J. (2016). Deep residual learning for "
"image recognition. In Proceedings of the Institute of Electrical and "
"Electronics Engineers Conference on Computer Vision and Pattern Recognition "
"(pp. 770–778). https://doi.org/10.1109/CVPR.2016.90",

"Henderson, P., Hu, J., Romoff, J., Brunskill, E., Jurafsky, D., &amp; Pineau, J. "
"(2020). Towards the systematic reporting of the energy and carbon footprints "
"of machine learning. Journal of Machine Learning Research, 21(248), 1–43.",

"Hoffmann, J., Borgeaud, S., Mensch, A., Buchatskaya, E., Cai, T., Rutherford, "
"E., de Las Casas, D., Hendricks, L. A., Welbl, J., Clark, A., Hennigan, T., "
"Noland, E., Millican, K., van den Driessche, G., Damoc, B., Guy, A., Osindero, "
"S., Simonyan, K., Elsen, E., … Sifre, L. (2022). Training compute-optimal "
"large language models. In Advances in Neural Information Processing Systems "
"(Vol. 35, pp. 30016–30030).",

"Iosup, A., Yigitbasi, N., &amp; Epema, D. (2011). On the performance "
"variability of production cloud services. In Proceedings of the 11th Institute "
"of Electrical and Electronics Engineers/Association for Computing Machinery "
"International Symposium on Cluster, Cloud and Grid Computing (pp. 104–113). "
"https://doi.org/10.1109/CCGrid.2011.22",

"Jeon, M., Venkataraman, S., Phanishayee, A., Qian, J., Xiao, W., &amp; Yang, F. "
"(2019). Analysis of large-scale multi-tenant graphics processing unit clusters "
"for deep neural network training workloads. In Proceedings of the 2019 USENIX "
"Annual Technical Conference (pp. 947–960). USENIX "
"Association.",

"Jonas, E., Schleier-Smith, J., Sreekanti, V., Tsai, C.-C., Khandelwal, A., Pu, "
"Q., Shankar, V., Carreira, J., Krauth, K., Yadwadkar, N., Gonzalez, J. E., "
"Popa, R. A., Stoica, I., &amp; Patterson, D. A. (2019). Cloud programming "
"simplified: A Berkeley view on serverless computing (Technical Report No. "
"UCB/EECS-2019-3). University of California, Berkeley.",

"Kaplan, J., McCandlish, S., Henighan, T., Brown, T. B., Chess, B., Child, R., "
"Gray, S., Radford, A., Wu, J., &amp; Amodei, D. (2020). Scaling laws for neural "
"language models. arXiv. https://doi.org/10.48550/arXiv.2001.08361",

"Kreuzberger, D., Kühl, N., &amp; Hirschl, S. (2023). Machine learning "
"operations: Overview, definition, and architecture. Institute of Electrical "
"and Electronics Engineers Access, 11, 31866–31879. "
"https://doi.org/10.1109/ACCESS.2023.3262138",

"Li, A., Song, S. L., Chen, J., Li, J., Liu, X., Tallent, N. R., &amp; Barker, K. "
"J. (2020). Evaluating modern graphics processing unit interconnect: "
"Peripheral component interconnect express, NVLink, NV-SLI, NVSwitch and "
"GPUDirect. Institute of Electrical and Electronics Engineers Transactions on "
"Parallel and Distributed Systems, 31(1), 94–110. "
"https://doi.org/10.1109/TPDS.2019.2928289",

"Luccioni, A. S., Viguier, S., &amp; Ligozat, A.-L. (2023). Estimating the carbon "
"footprint of BLOOM, a 176 billion parameter language model. Journal of Machine "
"Learning Research, 24(253), 1–15.",

"Luo, W., Fan, R., Li, Z., Du, D., Wang, Q., &amp; Chu, X. (2024). Benchmarking "
"and dissecting the Nvidia Hopper graphics processing unit architecture. In "
"Proceedings of the 2024 Institute of Electrical and Electronics Engineers "
"International Parallel and Distributed Processing Symposium (pp. 656–667). "
"https://doi.org/10.1109/IPDPS57955.2024.00064",

"Mattson, P., Cheng, C., Coleman, C., Diamos, G., Micikevicius, P., Patterson, "
"D., Tang, H., Wei, G.-Y., Bailis, P., Bittorf, V., Brooks, D., Chen, D., Dutta, "
"D., Gupta, U., Hazelwood, K., Hock, A., Huang, X., Kang, D., Kanter, D., … "
"Zaharia, M. (2020). MLPerf training benchmark. In Proceedings of Machine "
"Learning and Systems (Vol. 2, pp. 336–349).",

"Narayanan, D., Shoeybi, M., Casper, J., LeGresley, P., Patwary, M., "
"Korthikanti, V., Vainbrand, D., Kashinkunti, P., Bernauer, J., Catanzaro, B., "
"Phanishayee, A., &amp; Zaharia, M. (2021). Efficient large-scale language model "
"training on graphics processing unit clusters using Megatron-LM. In "
"Proceedings of the International Conference for High Performance Computing, "
"Networking, Storage and Analysis (Article 58). "
"https://doi.org/10.1145/3458817.3476209",

"Patterson, D., Gonzalez, J., Le, Q., Liang, C., Munguia, L.-M., Rothchild, D., "
"So, D., Texier, M., &amp; Dean, J. (2021). Carbon emissions and large neural "
"network training. arXiv. https://doi.org/10.48550/arXiv.2104.10350",

"Patterson, D., Gonzalez, J., Hölzle, U., Le, Q., Liang, C., Munguia, L.-M., "
"Rothchild, D., So, D. R., Texier, M., &amp; Dean, J. (2022). The carbon "
"footprint of machine learning training will plateau, then shrink. Computer, "
"55(7), 18–28. https://doi.org/10.1109/MC.2022.3148714",

"Pineau, J., Vincent-Lamarre, P., Sinha, K., Larivière, V., Beygelzimer, A., "
"d’Alché-Buc, F., Fox, E., &amp; Larochelle, H. (2021). Improving "
"reproducibility in machine learning research. Journal of Machine Learning "
"Research, 22(164), 1–20.",

"Reddi, V. J., Cheng, C., Kanter, D., Mattson, P., Schmuelling, G., Wu, C.-J., "
"Anderson, B., Breughe, M., Charlebois, M., Chou, W., Chukka, R., Coleman, C., "
"Davis, S., Deng, P., Diamos, G., Duke, J., Fick, D., Gardner, J. S., Hubara, "
"I., … Zhou, Y. (2020). MLPerf inference benchmark. In Proceedings of the "
"2020 Association for Computing Machinery/Institute of Electrical and "
"Electronics Engineers 47th Annual International Symposium on Computer "
"Architecture (pp. 446–459). https://doi.org/10.1109/ISCA45697.2020.00045",

"Sculley, D., Holt, G., Golovin, D., Davydov, E., Phillips, T., Ebner, D., "
"Chaudhary, V., Young, M., Crespo, J.-F., &amp; Dennison, D. (2015). Hidden "
"technical debt in machine learning systems. In Advances in Neural Information "
"Processing Systems (Vol. 28, pp. 2503–2511).",

"Sevilla, J., Heim, L., Ho, A., Besiroglu, T., Hobbhahn, M., &amp; Villalobos, P. "
"(2022). Compute trends across three eras of machine learning. In Proceedings "
"of the 2022 International Joint Conference on Neural Networks (pp. 1–8). "
"https://doi.org/10.1109/IJCNN55064.2022.9891914",

"Strubell, E., Ganesh, A., &amp; McCallum, A. (2019). Energy and policy "
"considerations for deep learning in natural language processing. In "
"Proceedings of the 57th Annual Meeting of the Association for Computational "
"Linguistics (pp. 3645–3650). https://doi.org/10.18653/v1/P19-1355",

"Thompson, N. C., Greenewald, K., Lee, K., &amp; Manso, G. F. (2020). The "
"computational limits of deep learning. arXiv. "
"https://doi.org/10.48550/arXiv.2007.05558",

"Thorpe, J., Zhao, P., Eyolfson, J., Qiao, Y., Jia, Z., Zhang, M., Netravali, "
"R., &amp; Xu, G. H. (2023). Bamboo: Making preemptible instances resilient for "
"affordable training of large deep neural networks. In Proceedings of the 20th "
"USENIX Symposium on Networked Systems Design and Implementation "
"(pp. 497–513). USENIX Association.",

"Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., "
"Kaiser, Ł., &amp; Polosukhin, I. (2017). Attention is all you need. In "
"Advances in Neural Information Processing Systems (Vol. 30, pp. 5998–6008).",

"Weng, Q., Xiao, W., Yu, Y., Wang, W., Wang, C., He, J., Li, Y., Zhang, L., Lin, "
"W., &amp; Ding, Y. (2022). Machine learning as a service in the wild: Workload "
"analysis and scheduling in large-scale heterogeneous graphics processing unit "
"clusters. In Proceedings of the 19th USENIX Symposium on Networked "
"Systems Design and Implementation (pp. 945–960). USENIX "
"Association.",

"Wu, C.-J., Raghavendra, R., Gupta, U., Acun, B., Ardalani, N., Maeng, K., "
"Chang, G., Aga, F., Huang, J., Bai, C., Gschwind, M., Gupta, A., Ott, M., "
"Melnikov, A., Candido, S., Brooks, D., Chauhan, G., Lee, B., Lee, H.-H., … "
"Hazelwood, K. (2022). Sustainable artificial intelligence: Environmental "
"implications, challenges and opportunities. In Proceedings of Machine Learning "
"and Systems (Vol. 4, pp. 795–813).",
]
for r in refs:
    P(r, REF)

# ---------------- Back matter ----------------
P("DATA AND CODE AVAILABILITY", H1)
P("The complete pipeline that produces every table and figure in this paper, "
  "together with the public input files, the accelerator normalization mapping, "
  "and the dated price snapshot, is released as an open artifact so that the "
  "atlas can be independently re-executed and refreshed. The repository contains "
  "the data files, the computation implementing Equations 1 through 5, the "
  "figure-generation scripts, and the MLPerf extraction script that reproduces "
  "the measured performance anchors from the public result logs, with a "
  "description of the exact public pricing endpoints used for each provider. The "
  "repository is publicly available at "
  "https://github.com/raitheone-svg/ijcac-gpu-atlas", BODY0)

P("COMPETING INTERESTS", H1)
P("The authors declare that there are no competing interests associated with "
  "this work.", BODY0)
P("FUNDING", H1)
P("This work received no specific grant from any funding agency in the public, "
  "commercial, or not-for-profit sectors.", BODY0)
P("AUTHOR BIOGRAPHIES", H1)
P("Sarthak Saptarshi Bandopadhyay (Member, Institute of Electrical and Electronics "
  "Engineers) is an independent researcher focusing on site reliability "
  "engineering and artificial-intelligence operations, based in Irving, Texas, "
  "United States. His work centers on cloud infrastructure reliability, "
  "performance evaluation, and cost optimization for machine learning workloads.",
  BODY0)
P("Akhilesh Rai is an independent researcher working in performance engineering, "
  "artificial intelligence, and site reliability engineering, based in Pune, "
  "India. He has a background in Python software development, with interests in "
  "the performance and cost characterization of cloud and machine learning "
  "systems.", BODY0)

doc = SimpleDocTemplate(OUT, pagesize=letter, topMargin=0.9*inch,
                        bottomMargin=0.9*inch, leftMargin=1.0*inch,
                        rightMargin=1.0*inch, title="Performance-Per-Dollar "
                        "Atlas for Cloud GPUs")
doc.build(story)

# crude word count of body (exclude references list text)
body_words = 0
import io
print("PDF written:", OUT)
print("Reference count:", len(refs))
