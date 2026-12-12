# Groundwork AI

Groundwork AI explores how specialized agents can support a technical literature investigation. Its [public repository](https://github.com/harshad-k-135/groundwork_ai) describes a research and orchestration system for paper discovery, extraction, summarization, citation analysis and structured reports.

## Problem and approach

Finding papers is only part of a literature review: results need deduplication, relevance checks and careful synthesis. The existing portfolio describes retrieval from research and web sources, ranking, synthesis, progress streaming and report export. The architecture separates these concerns so that a user can follow the workflow.

<div class="diagram"><span>Question</span> → <span>Retrieve</span> → <span>Rank</span> → <span>Synthesize</span> → <span>Report</span></div>

## Constraints and decisions

Search coverage, source availability, prompt limits and citation reliability constrain the result. A cited sentence is not automatically supported by the cited source; human review remains necessary. The portfolio describes work on concurrent retrieval, progress streaming and deployment.

## Experiments and limitations

No comparative evaluation is claimed here. Useful future work would compare single-agent and multi-agent workflows on a fixed question set, with blinded source-support review, latency and cost measurements. See the repository for setup, dependencies and reproducibility instructions.
