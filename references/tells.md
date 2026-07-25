# Full catalog of AI writing tells

Derived from Wikipedia's "Signs of AI writing" (WikiProject AI Cleanup) and its talk-page archives, which track which signals still hold and which have decayed.

Two warnings before the list.

No single item here proves anything. The Wikipedia editors are explicit that these are useful in combination and in context, never as a single-strike test. Humans use em dashes. Humans write in threes. A 2025 preprint found that even heavy LLM users misjudge roughly one article in ten.

The list decays. "Delve" is spent. "Underscore" is fading. Curly quotes fingerprint ChatGPT and DeepSeek but not Claude or Gemini. Treat the vocabulary section as perishable and the structural sections as durable.

## Contents

1. Puffery and inflated significance
2. Sentence-shape tics
3. Vagueness and editorializing
4. Transitions and structure
5. Formatting
6. Vocabulary
7. Leftover machinery
8. Rewrites

---

## 1. Puffery and inflated significance

- Adjective inflation: pivotal, vital, crucial, groundbreaking, transformative, seamless, robust, rich, vibrant, breathtaking, stunning, cutting-edge, state-of-the-art, world-class.
- Significance tails glued to the end of a sentence: "underscoring its importance," "highlighting the shift," "reflecting the continued relevance of," "emphasizing the significance of," "serving as a testament to," "cementing its place as."
- Heritage boilerplate: "rich cultural heritage," "enduring legacy," "plays a significant role," "stands as a symbol of."
- Manufactured context: linking a narrow fact to a broad movement it doesn't actually belong to. "This aligns with the growing trend toward..."
- Credibility padding: listing minor mentions, small awards, or trivial appearances to make a subject seem established.

The test: delete the phrase. If the sentence loses no information, it was puffery.

## 2. Sentence-shape tics

- **Negative parallelism.** "It's not X, it's Y." "Not merely X but Y." "Not only... but also." Currently the most recognizable single pattern.
- **The triplet negation.** "No mandate. No approval. Just power." A 2026 variant, spreading fast.
- **Rule of three.** Three adjectives, three noun phrases, three clauses, applied by reflex. Used to make superficial coverage look thorough. Watch also for lists of four built by tacking "and more" or "and so on" onto a triplet.
- **False ranges.** "From strategic planning to implementation support." "A range of meats from beef to chicken." The "from X to Y" frame implies a spectrum where none exists.
- **Copula inflation.** "Serves as a," "stands as a," "marks a," "represents a" in place of "is."
- **Participle tails.** "...which cut costs, demonstrating the value of the approach." The clause after the comma restates the clause before it.
- **Prepositional padding.** "Taking into account," "in the context of," "with regard to," "in terms of," "when it comes to."
- **Double-adjective stacking.** Nearly every noun arriving with two modifiers. "A robust, scalable solution for complex, evolving requirements."
- **Uniform rhythm.** Sentences and paragraphs of near-identical length throughout, with no short one for emphasis and no long one that builds.

## 3. Vagueness and editorializing

- Weasel attribution: "studies show," "experts say," "research suggests," "it has been described as," "some critics argue," "observers have noted," "many believe."
- One source's opinion generalized into a field consensus.
- Passive voice used to hide who is making a claim.
- Editorial insertions: "it's important to note," "it's worth remembering," "notably," "importantly," "no discussion would be complete without."
- Analysis that restates rather than explains. "The company grew 40%, showing strong growth."
- Hedging stacked on hedging: "may potentially," "could possibly," "somewhat likely."
- Both-sides balance appended where the user asked for a position.

## 4. Transitions and structure

- Filler connectives: moreover, furthermore, additionally, consequently, in essence, ultimately, notably.
- Terminal filler: in conclusion, in summary, overall, to sum up, all in all.
- Closing paragraphs that restate the piece and add nothing.
- Every paragraph opening with the same grammatical move.
- Formulaic section names dropped in regardless of fit: "Challenges," "Future Prospects," "Key Takeaways," "Benefits," "Conclusion."
- The intro that announces what the piece will do before doing it.
- Symmetric structure imposed on asymmetric material — three sections of three paragraphs each when the content doesn't divide that way.

## 5. Formatting

- Bulleted lists where each bullet opens with a bolded label and the sentence after it restates the label. **Scalability:** The system is designed to scale.
- Lists used for material that should be prose.
- Bold scattered through running paragraphs for emphasis.
- Title Case In Every Heading.
- Emoji in headers or as bullet markers.
- Curly quotes and apostrophes, sometimes mixed with straight ones in the same passage. Fingerprints ChatGPT and DeepSeek; Claude and Gemini generally use straight.
- Markdown syntax surviving into a context that doesn't render it.
- Heading levels starting at H3 with no H2 above them.
- Horizontal rules between every section.
- Em dashes, with the caveat that this signal has largely decayed. Reduce; don't purge.

## 6. Vocabulary

Perishable. Check against current usage rather than treating as permanent.

Still loud in 2026: tapestry, testament, realm, landscape (figurative), navigate (figurative), foster, leverage, harness, showcase, delve (largely dead but still flagged), intricate, nuanced, multifaceted, meticulous, holistic, comprehensive, robust, seamless, pivotal, crucial, myriad, plethora, boasts, elevate, unlock, empower, embark, journey (figurative), ever-evolving, fast-paced, game-changer, deep dive.

Grok-specific: causal, empirical, correlate, and continued heavy use of "underscore."

Read this list literally. A word being overused does not mean its synonyms are. And context matters: "underscore" is a tell in its figurative sense, not when it means an underline or incidental music.

## 7. Leftover machinery

- "I hope this helps." "Let me know if you need anything else." "Feel free to reach out."
- "As an AI language model..." and similar self-reference.
- Unfilled template slots: [Your Name], [Company], [insert detail here].
- Instructions to the user surviving into the output.
- Fabricated citations, dead links, wrong DOIs, plausible-looking references to work that doesn't exist.
- Contradictions between paragraphs.
- Technical terms used almost-correctly.

## 8. Rewrites

**Puffery**
Before: This pivotal integration serves as a testament to the team's commitment to seamless user experiences, underscoring the platform's continued relevance.
After: The integration cut sign-in from four steps to one.

**Negative parallelism**
Before: It's not just a monitoring tool, it's a complete observability platform.
After: It handles logs, traces, and metrics in one place. (Or state what it is and skip the contrast entirely.)

**Rule of three**
Before: The framework is fast, flexible, and easy to maintain.
After: The framework is fast, and the config lives in one file.

**Weasel attribution**
Before: Studies show that microservices improve deployment velocity.
After: Google's 2024 DORA report found elite teams deploy on demand. (If the source can't be named, cut the claim.)

**Editorial insertion**
Before: It's important to note that the migration will require downtime.
After: The migration will require downtime.

**False range**
Before: Our services range from initial consultation to ongoing support.
After: We do onboarding, integration work, and support contracts.

**Participle tail**
Before: We reduced build times by 60%, highlighting the effectiveness of the caching layer.
After: We reduced build times by 60% by adding a caching layer.

**Bolded-label list**
Before:
- **Performance:** The system is optimized for high performance.
- **Reliability:** The system is designed to be reliable.
After: The system handles 10k requests per second and has held 99.95% uptime since March.

**Closing summary**
Before: In conclusion, the new approach offers significant advantages in performance, maintainability, and developer experience.
After: (delete — end on the last real point)

**Uniform rhythm**
Before: The API was slow. The database queries were unoptimized. The caching layer was missing. The team decided to refactor.
After: The API was slow because nothing was cached and the queries had no indexes. So the team refactored.
