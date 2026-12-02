# Uganda contract-law reasoning prototype

An evidence-first Python foundation for exploring a reasoning system based on the Uganda Contracts Act and case law. It separates **definitions**, **statutory elements**, **user-asserted facts**, and **human-reviewed case applications**. An optional external LLM can explain the resulting evidence; it is not needed for the rule engine or search.

> **Research prototype, not legal advice or a complete statement of Uganda law.** Do not use it to make decisions or draft contracts without review by a qualified Ugandan lawyer. The 2023 edition is indexed at section level, but selected provisions in sections 2–170 have partial issue-spotting checklists, alongside unreviewed partial definition checklists for selected terms in sections 1, 67, 87 and 117, including three clauses of misrepresentation and paraphrases of the 20 section 1, seven Part VIII section 67 and six Part IX section 87 and three Part X section 117 definition terms. The historical 2010 version contains a section 10(1) checklist and two section 2 definitions. The remaining rules and subsections, exceptions, amendments, case law, court hierarchy and precedential treatment are **not formalized**. A missing element is not an automatic legal conclusion, and even all asserted elements do not establish validity. The historical source must be checked against law applicable at the relevant time.

## Run

Requires Python 3.10 or later; the core has no third-party dependencies.

```sh
python3 -m contract_reasoner analyze --facts examples/facts.json
python3 -m contract_reasoner analyze --rule 22 --facts examples/uncertainty-facts.json
python3 -m contract_reasoner analyze --rule '2(1)' --facts examples/offer-communication-facts.json
python3 -m contract_reasoner analyze --rule '112(2)' --facts examples/pledge-proceeds-facts.json
python3 -m contract_reasoner rules --rule '2(1)'
python3 -m contract_reasoner definitions --term acceptance
python3 -m contract_reasoner definition-checks --check 'misrepresentation(a)'
python3 -m contract_reasoner definition-checks --check 's1:offer'
python3 -m contract_reasoner definition-checks --check 's67:contract_of_guarantee'
python3 -m contract_reasoner definition-checks --check 's87:bailment'
python3 -m contract_reasoner definition-checks --check 's117:agent'
python3 -m contract_reasoner analyze-definition --check 's1:offer' --facts examples/definition-offer-facts.json
python3 -m contract_reasoner coverage --section 13
python3 -m unittest discover -s tests -v
```

`coverage` lists all 170 sections and the Schedule of the 31 December 2023 consolidation using short topic labels. An unreviewed, partial provision-level inventory is included for sections 1–170 and the Schedule; it marks individual provisions as executable checklists, included in a parent checklist, indexed only, structural parents with named child checklists, or definition sections; the Schedule value is marked as a non-executable paraphrase. The inventory can omit internal structure and has not been legally reviewed. Other entries without an executable checklist are identifiers or definition paraphrases, not rule implementations. This is a navigation inventory, **not** the text of the Act or a formalization of every rule. `coverage --section N` shows a section's status. All rule and definition outputs cite **Contracts Act, Cap. 284** with the relevant section and edition. Only the listed checklists are executable; the engine rejects attempts to assess other sections. Sections 1, 67, 87 and 117 have selected partial term checklists, including three separate misrepresentation definition-clause checklists, alongside definition paraphrases. The per-term inventory distinguishes these from terms with paraphrases only. These are not complete executable definitions or legal conclusions; consult the full text and each contextual qualification. Structural-parent references do not establish that their children exhaust the provision or that the checklists are legally correct. Section 67 describes a guarantee as oral or written, while section 9(6) separately requires guarantees and indemnities to be in writing: the relationship and effect of noncompliance require legal review. Section 68 uses the term “promisor” in places where its application to the indemnity holder requires careful interpretation; the checks preserve that wording rather than silently correcting it. Section 8(1), for example, has only a contextual navigation checklist, not a rule establishing a promise. For section 90(3), the relationship with the preceding fault and disclosure subsections requires review. Section 105(2) uses “compensation” where subsection (3) refers to “reward”; the checklists preserve that distinction rather than resolving it. Section 106 is modeled cautiously with its goods qualification applied to both owner alternatives; its construction requires review. The 2023 source states that the pledgee is **not** entitled to extraordinary preservation expenses in section 111 and the pledgor is **not** liable for a sale shortfall in section 112(2); the checklists preserve these negative words rather than silently changing them. Section 114(2) states that the pledgee is to be taken to act in good faith and without specified notice, whereas section 114(4) has express conditions and refers to “other goods”. These provisions and their interpretation require particular verification against authoritative text, amendments and case law. Sections 124(2)–(3) permit sub-agent employment in specified situations while section 125(4) states that an agent cannot delegate authority to act; their interaction needs legal review. Section 126 has joined wording whose structure requires interpretation; section 133 uses “right to interest”. Section 143 cross-refers to section 146 (agent accounts), and that reference needs verification rather than silent correction. Section 159(1) refers to binding effect “between the agent and the principal”, and section 169(2) refers to the “authority of a principal”; both are preserved for verification rather than silently rewritten. The Schedule in the 2023 edition states one currency point equals 20,000 shillings; the value is a static, unreviewed edition-specific paraphrase, not an automatically current conversion. Verify any later amendment made under section 170. Section 40(3) refers to persons who make a joint promise despite its joint-rights context; it is not silently rewritten as promisees. Section titles and mappings are unreviewed and must be checked against the source.

### Source-audit notes for early provisions

The 2023 source's section 17 says a contract entered into by mistake concerning a law in force in Uganda is void. This surprising wording is reported, not silently replaced with a contrary rule; verify the authoritative text, subsequent amendments and judicial interpretation. Section 24(2)'s joined “or” wording about supervening impossibility or unlawfulness and an event the promisor could not prevent is represented as two issue branches, not as a resolved construction. Section 5(b)'s wording about absence of communicated acceptance and prescribed versus reasonable time also needs review. None of these checks determines voidness or revocation.

Section 6(1) now models the express prescribed-manner exception without assuming whether the prescribed manner was followed or the offeror demanded it. Review subsections 6(2)–(3) separately. **Input change:** `acceptance_in_prescribed_manner` and `offeror_deemed_to_accept_manner_under_6_3` are no longer accepted by the `6(1)` checklist; remove them from saved inputs and inspect the other checklists rather than treating this check as formation. Section 9(1), section 17 and section 22 now return the three-valued condition indicator; the historical 2010 section 10(1) model is unchanged. An asserted match remains only a match to user assertions.

Select the historical edition using `--version 2010-05-28` (formation is then section 10(1), rather than 9(1)). The historical Act commenced on 15 September 2011, not on its publication date. The program does not determine which edition applies to a dispute.

Facts are JSON booleans (`true`/`false`) or `null` (unknown). Omitted elements are also unknown. These are **user assertions**, not findings inferred from narrative; `false` means reported absent or disputed. The output includes the selected source version, modeled rule, unknown elements, and limits. `rules --rule '2(1)'` shows expected keys and nested `all`/`any` conditions. The condition indicator reflects only supplied assertions: it is not an automatically determined legal consequence. Unknown values propagate through those conditions; alternatives can match even if another branch is unknown. The engine does not automatically connect one section's factual findings to another, and checks only some explicit contradictions. Invalid or unrecognized fields fail rather than silently disappearing.

### Source-audit notes for performance and non-gratuitous benefits

Section 43's partial checklist distinguishes the order expressly fixed by the contract from the order required by the transaction's nature when no order is expressly fixed; it does not infer either order or determine a breach. Section 48 addresses the creditor's discretion to apply payment to an eligible debt, not proof that the creditor already selected it. Section 57(2) expressly excludes **compensation** where the person sought to be charged had no opportunity to accept or reject a benefit; it does not expressly mention restoration. The interaction with section 57(1)'s wording on compensation and restoration requires legal review. A match under section 57(1) does not resolve section 57(2) or establish either remedy. Section 55's wording about a promisor being exempted by the promisee's neglect or refusal “to perform the promise” is preserved for verification, not silently corrected.

**Saved-input changes:** section 43 now needs assertions about the applicable order and whether performance follows it, rather than merely the existence of reciprocal promises. Section 48 replaces `creditor_selected_lawful_due_payable_debt` with `debtor_made_payment` and `lawful_debt_actually_due_and_payable_by_debtor` alongside the existing no-indication fields. Section 57(1) no longer accepts `person_sought_to_be_charged_had_opportunity_to_accept_or_reject`; assess the separate section 57(2) checklist using its no-opportunity field. Reassess saved inputs rather than treating these matches as decisions.

### Source-audit notes for indemnity and guarantee

Section 70(1) compares the extent of the guarantor's liability with the principal debtor's unless the contract provides otherwise; the checklist no longer assumes that the debtor's liability is positive. Section 85 refers to a share of the **whole debt or the part remaining unpaid**; its check no longer requires an unpaid-debt assertion for every case. It does not select the amount or calculate a contribution, and the wording and its application to duties require review. Sections 82 and 83 describe specified guarantees as void or not valid, respectively; the program does not determine invalidity. Section 75's compromise or promise assertions refer to the contract between the creditor and principal debtor. Review the complete Act, including section 86 and terms to the contrary.

**Saved-input changes:** remove `principal_debtor_liable` from section 70(1) inputs and `whole_or_part_of_debt_unpaid_by_principal_debtor` from section 85 inputs; the API rejects these old fields rather than silently ignoring them. A match under either revised check does not establish liability, discharge, any contribution or its amount.

The Python `available_rules`, `analyze` and `analyze_definition` outputs are detached copies: mutating a returned rule, definition or Act metadata does not change later calls. This is an output-isolation safeguard, not a review or an integrity guarantee against modifications to source modules.

### Source-audit notes for bailment and pledge

Section 96's partial checklist applies its no-remuneration qualification to both its stated activity alternatives; the construction needs legal review. The source's section 114(4) refers to “other goods.” **Saved-input change:** its checklist now asks for `statutory_other_goods_reference_applies` as a separate legal-context assertion. The code does not determine what “other goods” means or whether the reference applies; the source, interpretation and applicable law require review. Without that assertion the condition can remain unknown.

For sections 27, 112(2), 125(3), 128, 141, 144(2), 145(2) and 165, analysis also returns separate `branch_indicators` for the modeled alternatives and a conditional source-effect description for each. For example, the shortfall and surplus branches in section 112(2) have different effects in the 2023 text. Effects are stated **only if applicable**; even an `asserted_match` is a match to unverified user assertions, not a finding of entitlement or liability. An unknown branch is not resolved, and an equal-proceeds case is not covered by those branches. Section 112(2)'s unusual negative wording for a shortfall remains subject to verification.

### Source-audit notes for agency

Section 125(3)'s sub-agent-to-agent responsibility issue is now separated from the principal-facing issue, whose stated exception concerns fraud or wilful wrongdoing. Section 128's selection-duty issue is separated from the qualified non-responsibility where the stated prudence is exercised. Consequently, `condition_indicator` for those two sections now reflects the main issue, while the conditional branch indicators show the separate qualifications. A failed or unknown branch does **not** establish the result of an exception or liability. Sections 141, 144(2), 145(2) and 165 likewise distinguish their party-specific or consequence-specific branches. None of the branches makes a legal finding; check the text, circumstances, related provisions and applicable law.

## Continuous auto-continue worker

`contract_reasoner.auto_continue` provides a **resumable local review queue** and optional model-generated **draft proposals**. It is not the assistant running indefinitely: it cannot autonomously verify law, make or approve executable checklists, perform legal review, edit source code, commit or push. It creates content-addressed review packets for all sections and the Schedule, with indexed-only sections first in `queue.json`; existing partial checklists still require review. Each polling cycle starts a fresh Python process, so changes to the repository's coverage are reflected in new packets and the queue. Earlier packets and draft files are not overwritten. Review-packet v2 includes hashes of the registered checklist data so that changes to existing conditions, elements or limitations generate a new packet even when the identifiers stay the same. These fingerprints do not capture every evaluator, dependency or legal change and do not verify correctness. A file lock prevents overlapping cycles for one output directory. The watch loop needs a persistent supervised host to survive a restart or session termination; it uses POSIX file locking.

The default empty manifest does **not** call any model or download legislation. It creates no new substantive rule code; it only maintains the queue. For continuous model-assisted proposals, independently obtain authorised local **plain-text** excerpts and permission for both local processing **and AI input**, then configure an accessible OpenAI-compatible HTTPS endpoint. ULII's restrictions described below still apply; public access alone is not permission for AI input. No text or credentials are bundled, and the current sandbox may not be able to reach the endpoint. A model may fabricate or omit law: its output is shape-checked only and remains a non-executable `draft` requiring qualified human source review, exception/case-law checks, implementation and tests. It is never automatically imported into the reasoner.

```sh
mkdir -p data/act-text data/auto-continue
# Only create an empty manifest if there is not already one:
test -e data/auto-continue-manifest.json || printf '[]\n' > data/auto-continue-manifest.json
# One pass, no model calls when the manifest has no enabled entries:
python3 -m contract_reasoner.auto_continue --manifest data/auto-continue-manifest.json \
  --root data/act-text --output data/auto-continue
# Continuous local queue scanning (Ctrl-C to stop):
python3 -m contract_reasoner.auto_continue --manifest data/auto-continue-manifest.json \
  --root data/act-text --output data/auto-continue --watch --poll 60 --workers 2
```

For optional model drafting, use `examples/auto-continue-manifest.json` as a **disabled template**. For each enabled job, put a permitted UTF-8 `.txt` excerpt inside the root, identify its exact 2023 section or subsection, record the actual stable source URL, and confirm `rights_confirmed`, `ai_input_permitted` and a meaningful rights note. These flags are assertions, not proof of permission; the worker does not verify source identity, edition or legal correctness. Supply the endpoint and model through `AUTO_CONTINUE_ENDPOINT` and `AUTO_CONTINUE_MODEL`, and, if required, its credential through `LLM_API_KEY` in the environment. **Do not put credentials in the manifest or repository.** Restart the worker with `--allow-send-data` to explicitly permit transmission. A running default worker does not inherit later changes to your shell environment or automatically gain permission to send data. The endpoint receives the local excerpt and provision identifier; provider redirects are not followed. Review privacy, provider retention and charges before enabling jobs.

Up to four jobs run concurrently. A source/config fingerprint prevents repeated requests and keeps old outputs; failed requests require an explicit one-shot `--retry-errors` and are not retried on every watch cycle. Correct the cause before retrying. Manifest validation is all-or-nothing before requests, so one invalid enabled entry blocks that cycle. Local packets, source text, drafts and error markers are under the ignored `data/` directory and are **not encrypted**. The source-text path is constrained to the input root; avoid confidential material without authority. Tests mock the model request; no real model-generated legal proposal has been validated by this project.

## Add case-law applications

No real cases are included or invented. Obtain the full judgment from a reliable source with permission, verify the citation, court, dates, applicable statutory version, facts, holding, pinpoint citations and subsequent treatment, then have a qualified reviewer check each record. Start with `examples/case-template.json`: replace every placeholder and change `review_status` from `draft` to `approved` **only after human review**. A status string is a workflow gate, not proof the review occurred. Use one record per decision. For the 2023 version, `sections` may contain section numbers 1–170, the Schedule, or a section/subsection such as `9(1)` or `3(2)(a)`. The importer checks only the parent section and syntax, not whether a subsection exists or the case actually applies it. The historical version currently supports only `10(1)`. Enter the statute version applicable to the judgment's application, not just its decision date; have a lawyer verify every linkage. No judgment is automatically scraped or approved. The optional local PDF pipeline below produces separate drafts only.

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

## Local case PDF queue (optional)

ULII's [terms](https://ulii.org/en/terms-of-use/) prohibit scraping and bulk downloading; its [robots file](https://ulii.org/robots.txt) restricts judgment crawling and signals `ai-input=no` and `ai-train=no` for general access. Obtain permission and an authorised source or bulk-access arrangement before processing materials. **This pipeline never crawls, searches or downloads ULII.** Local keyword search operates only on PDFs you have already supplied and are authorised to process. The manifest's `rights_confirmed` and `rights_note` are your assertions, not proof of rights. Do not use the resulting text as model input or for training without the required separate rights. Check licensing, privacy, and collection-specific conditions; public access alone is not permission for every use.

For targeted discovery, use permitted/manual searches and record the result's **actual** judgment-page and PDF links. The judgment page's Download link must be inspected: [Attorney General v Alpha Gama, 2024 UGSC 44](https://ulii.org/en/akn/ug/judgment/ugsc/2024/44/eng@2024-11-28) displayed a PDF link ending in [`/source`](https://ulii.org/en/akn/ug/judgment/ugsc/2024/44/eng@2024-11-28/source); [National Council for Higher Education v Anifa Kawooya Bangirana, 2015 UGSC 9](https://ulii.org/en/akn/ug/judgment/ugsc/2015/9/eng@2015-05-12) displayed a DOCX at `/source` and a PDF at [`/source.pdf`](https://ulii.org/en/akn/ug/judgment/ugsc/2015/9/eng@2015-05-12/source.pdf). These are examples, **not** a URL-generation rule or a guarantee that URLs never change. The local manifest preserves the supplied HTTPS URLs exactly and rejects expiring query-string links; it does not check their availability, identity or permanence.

Install the optional Python extractor; OCR of scanned or low-text pages additionally requires system `pdftoppm` (Poppler), `tesseract`, and its English language data. Only run on trusted files and protect personal information. The workers limit PDFs to 100 MB, inspect at most 200 pages and cap extracted characters per page; oversized or incomplete records require manual handling. OCR can introduce errors and may miss text.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-case-pipeline.txt
mkdir -p data/case-pdfs data/case-drafts
# Replace example placeholders, record permissions, and place authorised local PDFs in data/case-pdfs.
# Do not set rights_confirmed to true unless processing is authorised.
.venv/bin/python -m contract_reasoner.case_pipeline run \
  --manifest data/case-manifest.json --root data/case-pdfs --output data/case-drafts --workers 2
# Search only the extracted local drafts:
.venv/bin/python -m contract_reasoner.case_pipeline search --output data/case-drafts --query 'free consent'
```

`examples/case-pipeline-manifest.json` is a **disabled template**, not an instruction to download or a verified legal interpretation. It records the source and PDF URLs separately; `pdf_path` must be a relative path inside the chosen PDF root. For a continuous local worker, add `--watch --poll 60`: up to four local jobs execute concurrently, unchanged files are skipped, and no web requests are made. Stop with Ctrl-C; use a supervised persistent host if operation must survive session restarts. Do not run multiple writers against the same output directory. Missing OCR tools, unreadable pages, and truncated files remain `partial_manual_review`; after fixing OCR tools, use a one-shot `--retry-partial`. A crash or missing file is reported per job and retried on a later pass. Data under `data/` is ignored by Git, not encrypted.

Each result retains the user-supplied metadata and URLs, a SHA-256 digest, per-page text and extraction method, and `review_status: draft`. A user-labelled Supreme Court record is marked **candidate interpretation**, not an automatically identified holding or established precedent. Human review must verify court, citations, applicability, actual ratio, statute edition, pinpoints and later treatment. Drafts are not automatically imported into the approved corpus or sent to an LLM. A reviewer must create a separate approved case record only if use and licensing are permitted.

## Optional LLM narrative

Supply your own OpenAI-compatible HTTPS chat-completions endpoint and model; none is bundled, and no provider credentials are stored in the repository. The endpoint receives the report, user query and case records. Obtain consent and remove sensitive data before sending. The runtime must be able to reach the endpoint; network access may be restricted in some environments.

```sh
export LLM_API_KEY='your-provider-key' # if required by your provider
python3 -m contract_reasoner analyze --facts examples/facts.json \
  --cases data/cases.json --query 'agreement consent' \
  --llm-endpoint https://YOUR-PROVIDER/v1/chat/completions \
  --llm-model YOUR-MODEL --allow-send-data --confirm-rights-for-llm
```

The report contains ULII-derived statute descriptions. ULII's published robots signals include `ai-input=no` and `ai-train=no` for general access. Do not pass these materials to an LLM or use them for training without appropriate permission. The additional `--confirm-rights-for-llm` flag is your explicit assertion that you have permission for all report materials; it does not establish that permission. Each retrieved case must also have `ai_input_permission: true`, verified by the reviewer. The local PDF pipeline never sends content to a model.

The generated narrative is labeled unverified and can hallucinate or follow malicious text despite the prompt; independently check every statement and citation. No automatic feedback from an LLM is imported into the corpus. Do not use this prototype to send client data to a provider without appropriate authorization and safeguards.

## Statutory provenance and scope

The revised inventory and modeled descriptions refer to [Uganda Contracts Act, Chapter 284, consolidated version dated 31 December 2023 (ULII)](https://ulii.org/akn/ug/act/2010/7/eng@2023-12-31). The separate historical formation model refers to [Act 7 of 2010, version dated 28 May 2010 (ULII)](https://ulii.org/akn/ug/act/2010/7/eng@2010-05-28). ULII's source texts are licensed CC BY-NC-SA 4.0; this repository does not redistribute the texts. Topic labels and models are limited paraphrases; consult the source directly. The 2023 consolidation renumbered provisions, so do not assume a section number means the same thing in both editions. Check legislation in force on the relevant date, later amendments, and other applicable law before relying on it. No claim is made that the Boolean model captures legal nuance or can be applied without interpretation.

The requested full-Act and subsection-by-subsection implementation is not complete. To complete it, qualified reviewers need to decompose each provision and subsection into sourced conditions, exceptions, consequences and cross-references; review version mappings and definitions; attach verified, pinpointed case applications and treatment; and create tests for each rule. Those tasks have **not** been completed by the section inventory. Adding rules based on unreviewed model output is unsafe.

### Partial definition checklists

`definition-checks` and `analyze-definition` use identifiers scoped to the named definition, not fabricated subsection numbers: `s1:offer` identifies the section 1 definition of offer; `misrepresentation(a)`, `(b)`, and `(c)` are paragraphs in the section 1 definition. Coverage for sections 1, 67, 87 and 117 lists each term and the checklists available for it. They are partial issue checks, not exhaustive definitions; the currency point is a static Schedule-linked paraphrase, not a Boolean definition checklist. The section 1 document-of-title definition is inclusive: a modeled non-match does not exclude a document. Its ordinary-course wording needs legal review. The voidable-contract check addresses only the option wording: the source also joins wording about a contract ceasing to be enforceable and becoming void; that relationship is not resolved. They apply only to the 2023 edition and evaluate user assertions with three-valued logic; absent facts remain unknown. For paragraph (a), the source's unusual “or” is modeled as two alternatives rather than silently imposing the second alternative's falsity and belief elements on the first; its wording and interpretation require qualified review. Paragraph (c) does not require an assertion of innocence. The coercion checklist does not add an unexpressed unlawfulness qualification to threatened detention; the wording requires legal review. Certain terms use composite legal assertions rather than inferring their contents. The checks do not assess the separate consequences in section 15 and are not connected automatically to other section checklists. Section 67 checklists are scoped to Part VIII unless context otherwise requires; their scope is disclosed but not automatically determined from facts. The contract-of-guarantee definition states it may be oral or written, while section 9(6) separately requires guarantee and indemnity contracts in writing; the model does not resolve this interaction or decide validity. Section 87 checklists are scoped to Part IX and section 117 checklists to Part X unless context otherwise requires; the scope is disclosed, not automatically determined. The section 87 bailment check does not automatically apply sections 88–89, and whether the deliverer's direction qualifies the return branch needs review. Agency and sub-agent checks do not establish capacity, authority, proper appointment or liability, and do not automatically apply sections 118–128. A `not_matched` indicator concerns only the selected partial check and does not rule out the definition under other provisions or interpretations.
