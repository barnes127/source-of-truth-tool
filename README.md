# Source of Truth Tool

A local-first Python CLI tool for collecting sources, extracting and managing claims, attaching evidence, evaluating confidence, and generating structured truth records.

This tool is part of a broader small ecosystem of tools and is designed to act as a trusted knowledge layer that other tools can build on later.

## Purpose

The Source of Truth Tool helps turn raw information into structured, reviewable records by letting you:

- store source material
- create and review claims
- attach supporting or contradicting evidence
- score claims with a rule-based truth engine
- generate truth records by topic
- export summaries for downstream use

## V1 Features

- local-first Python CLI workflow
- JSON-backed storage
- source management
- claim management
- evidence management
- claim suggestion automation from source text
- duplicate checking for exact claim matches
- rule-based truth scoring
- truth record generation by topic
- export to text, markdown, and JSON
- review/edit flows for sources, claims, and evidence
- input validation and cleaner CLI error handling

## Project Structure

```text
source-of-truth-tool/
├── main.py
├── cli.py
├── models.py
├── storage.py
├── utils.py
├── config.py
├── source_manager.py
├── claim_manager.py
├── evidence_manager.py
├── automation.py
├── truth_engine.py
├── exporter.py
├── data/
├── sample_data/
├── tests/
├── exports/
├── README.md
└── .gitignore

##Core Data Types

Source

- Represents a piece of input material such as a note, article, manual entry, or other imported text.

Claim

- Represents a statement that may be true, false, uncertain, conflicting, or in need of review.

Evidence

- Represents the relationship between a source and a claim, including whether the source supports or contradicts the claim.

Truth Record

- Represents the best current structured summary for a topic based on evaluated claims and linked evidence.

##Installation
Requirements
Python 3.10+ recommended
Setup

Clone the repo and enter the project folder:

git clone <your-repo-url>
cd source-of-truth-tool

##Run the tool:

python3 main.py

- The tool initializes its storage files automatically on first run.

##CLI Commands
Source Commands

Add a source:

- python3 main.py add-source --title "Water Note" --type note --author "Branden" --text "Water boils at 100C at sea level."

List sources:

- python3 main.py list-sources

Get one source:

- python3 main.py get-source --source-id src_001

Search sources:

- python3 main.py search-sources water

Review/update a source:

- python3 main.py review-source --source-id src_001 --title "Updated Water Note" --tags "science,water"

Claim Commands

Add a claim:

- python3 main.py add-claim --text "Water boils at 100C at sea level." --topic science --source-ids src_001

List claims:

- python3 main.py list-claims

Get one claim:

- python3 main.py get-claim --claim-id clm_001

Search claims:

- python3 main.py search-claims water

Review/update a claim:

- python3 main.py review-claim --claim-id clm_001 --status verified --confidence 0.95

Evidence Commands

Add evidence:

- python3 main.py add-evidence --claim-id clm_001 --source-id src_001 --snippet "Water boils at 100C at sea level." --relation supports --strength 4

List evidence:

- python3 main.py list-evidence

Get one evidence record:

- python3 main.py get-evidence --evidence-id evd_001

Review/update evidence:

- python3 main.py review-evidence --evidence-id evd_001 --relation contradicts --strength 2

Automation Commands

Suggest claims from a source:

- python3 main.py suggest-claims --source-id src_001

Show only non-duplicate suggestions:

- python3 main.py suggest-claims --source-id src_001 --only-new

Truth Engine Commands

Build truth records:

- python3 main.py build-truths

Show truth records:

- python3 main.py show-truths

Export Commands

Export as text:

- python3 main.py export-summary --format txt

Export as markdown:

- python3 main.py export-summary --format md

Export as JSON:

- python3 main.py export-summary --format json

##Example Workflow

Add a source

Suggest or manually add claims

Link evidence to claims

Build truth records

Review results

Export the truth summary

Example:

- python3 main.py add-source --title "Water Note" --type note --author "Branden" --text "Water boils at 100C at sea level. Water freezes at 0C under standard pressure."
- python3 main.py suggest-claims --source-id src_001
- python3 main.py add-claim --text "Water boils at 100C at sea level." --topic science --source-ids src_001
- python3 main.py add-evidence --claim-id clm_001 --source-id src_001 --snippet "Water boils at 100C at sea level." --relation supports --strength 4
- python3 main.py build-truths
- python3 main.py show-truths
- python3 main.py export-summary --format md

##Current V1 Limitations

- duplicate detection is exact-match only
- truth record IDs are rebuild-based, not yet topic-stable
- truth scoring is rule-based and intentionally simple
- storage is JSON-based, not yet SQLite or graph-backed
- automation is lightweight and heuristic-based
- no GUI yet
- no PDF parsing yet
- no semantic similarity matching yet
