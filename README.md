# Uganda contract-law reasoning prototype

An evidence-first Python foundation for exploring a reasoning system based on the Uganda Contracts Act and case law. It separates **definitions**, **statutory elements**, **user-asserted facts**, and **human-reviewed case applications**. An optional external LLM can explain the resulting evidence; it is not needed for the rule engine or search.

> **Research prototype, not legal advice or a complete statement of Uganda law.** Do not use it to make decisions or draft contracts without review by a qualified Ugandan lawyer. The 2023 edition is indexed at section level, but selected provisions in sections 2–9, 17 and 22 have partial issue-spotting checklists, alongside unreviewed paraphrases of the 20 section 1 definition terms. The historical 2010 version contains a section 10(1) checklist and two section 2 definitions. The remaining rules and subsections, exceptions, amendments, case law, court hierarchy and precedential treatment are **not formalized**. A missing element is not an automatic legal conclusion, and even all asserted elements do not establish validity. The historical source must be checked against law applicable at the relevant time.

## Run

Requires Python 3.10 or later; the core has no third-party dependencies.

```sh
python3 -m contract_reasoner analyze --facts examples/facts.json
python3 -m contract_reasoner analyze --rule 22 --facts examples/uncertainty-facts.json
python3 -m contract_reasoner analyze --rule '2(1)' --facts examples/offer-communication-facts.json
python3 -m contract_reasoner rules --rule '2(1)'
python3 -m contract_reasoner definitions --term acceptance
python3 -m contract_reasoner coverage --section 2
python3 -m unittest discover -s tests -v
```

`coverage` lists all 170 sections and the Schedule of the 31 December 2023 consolidation using short topic labels. It is a navigation inventory, **not** the text of the Act, a subsection-level inventory, or a formalization of every rule. `coverage --section N` shows a section's status. Only the listed checklists are executable; the engine rejects attempts to assess other sections. The section 1 labels are paraphrases, not executable definitions; consult the full text and its contextual qualification. Section 8(1), for example, is a general contextual statement rather than a separately executable checklist. Section titles and mappings are unreviewed and must be checked against the source.

Select the historical edition using `--version 2010-05-28` (formation is then section 10(1), rather than 9(1)). The historical Act commenced on 15 September 2011, not on its publication date. The program does not determine which edition applies to a dispute.

Facts are JSON booleans (`true`/`false`) or `null` (unknown). Omitted elements are also unknown. These are **user assertions**, not findings inferred from narrative; `false` means reported absent or disputed. The output includes the selected source version, modeled rule, unknown elements, and limits. `rules --rule '2(1)'` shows expected keys and nested `all`/`any` conditions. The condition indicator reflects only supplied assertions: it is not an automatically determined legal consequence. Unknown values propagate through those conditions; alternatives can match even if another branch is unknown. The engine does not automatically connect one section's factual findings to another, and checks only some explicit contradictions. Invalid or unrecognized fields fail rather than silently disappearing.

## Add case-law applications

No real cases are included or invented. Obtain the full judgment from a reliable source with permission, verify the citation, court, dates, applicable statutory version, facts, holding, pinpoint citations and subsequent treatment, then have a qualified reviewer check each record. Start with `examples/case-template.json`: replace every placeholder and change `review_status` from `draft` to `approved` **only after human review**. A status string is a workflow gate, not proof the review occurred. Use one record per decision. For the 2023 version, `sections` may contain section numbers 1–170, the Schedule, or a section/subsection such as `9(1)` or `3(2)(a)`. The importer checks only the parent section and syntax, not whether a subsection exists or the case actually applies it. The historical version currently supports only `10(1)`. Enter the statute version applicable to the judgment's application, not just its decision date; have a lawyer verify every linkage. No judgment is automatically scraped or ingested.

```sh
# Once the template is completed and reviewed:
python3 -m contract_reasoner import-cases --input reviewed-cases.json --cases data/cases.json
python3 -m contract_reasoner analyze --facts examples/facts.json \
  --cases data/cases.json --query 'agreement consent payment'
```

To search cases for any indexed 2023 section (independently of whether a checklist is implemented):

```sh
python3 -m contract_reasoner search-cases --cases data/cases.json \
  --version 2023-12-31 --section 22 --query 'uncertainty'
```

Case matching requires **exact section and version**: a `9` case will not be silently included for `9(1)`, nor will a 2010 citation be treated as its renumbered 2023 counterpart. Record each legally reviewed link explicitly. The engine does not determine whether an edition was in force at the case date.

Import validates the entire batch, rejects duplicate IDs and unapproved entries, and replaces the local corpus atomically. It is intended for single-user local use; concurrent writers can overwrite one another. Keep copies and do not include confidential or privileged material without authority. The `data/` directory is ignored by Git; other case files are not automatically protected.

**What learns:** every search rebuilds a TF-IDF index from approved case facts and holdings. Adding reviewed cases changes the corpus statistics and retrieval rankings without code changes. This is adaptive retrieval, **not autonomous legal learning, model training, fine-tuning, or automatic validation**; it does not update statutory rules, assign binding authority, or determine outcomes. Lexical matches can miss relevant decisions or rank irrelevant ones highly. Review cases individually, including contrary and later authorities, court hierarchy, factual distinctions and current treatment. The corpus may be incomplete, biased or out of date.

## Optional LLM narrative

Supply your own OpenAI-compatible HTTPS chat-completions endpoint and model; none is bundled, and no provider credentials are stored in the repository. The endpoint receives the report, user query and case records. Obtain consent and remove sensitive data before sending. The runtime must be able to reach the endpoint; network access may be restricted in some environments.

```sh
export LLM_API_KEY='your-provider-key' # if required by your provider
python3 -m contract_reasoner analyze --facts examples/facts.json \
  --cases data/cases.json --query 'agreement consent' \
  --llm-endpoint https://YOUR-PROVIDER/v1/chat/completions \
  --llm-model YOUR-MODEL --allow-send-data
```

The generated narrative is labeled unverified and can hallucinate or follow malicious text despite the prompt; independently check every statement and citation. No automatic feedback from an LLM is imported into the corpus. Do not use this prototype to send client data to a provider without appropriate authorization and safeguards.

## Statutory provenance and scope

The revised inventory and modeled descriptions refer to [Uganda Contracts Act, Chapter 284, consolidated version dated 31 December 2023 (ULII)](https://ulii.org/akn/ug/act/2010/7/eng@2023-12-31). The separate historical formation model refers to [Act 7 of 2010, version dated 28 May 2010 (ULII)](https://ulii.org/akn/ug/act/2010/7/eng@2010-05-28). ULII's source texts are licensed CC BY-NC-SA 4.0; this repository does not redistribute the texts. Topic labels and models are limited paraphrases; consult the source directly. The 2023 consolidation renumbered provisions, so do not assume a section number means the same thing in both editions. Check legislation in force on the relevant date, later amendments, and other applicable law before relying on it. No claim is made that the Boolean model captures legal nuance or can be applied without interpretation.

To complete the user's full-act objective, qualified reviewers need to decompose each provision and subsection into sourced conditions, exceptions, consequences and cross-references; review version mappings and definitions; attach verified, pinpointed case applications and treatment; and create tests for each rule. Those tasks have **not** been completed by the section inventory. Adding rules based on unreviewed model output is unsafe.
