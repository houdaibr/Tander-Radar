# Features: v1 (core product)

Each feature lists: **what** it is, the **user value**, **acceptance criteria** (how we know it's done)
and the **design choices** we made, with their trade-offs. Technical choices are explained in [tech-decisions.md](tech-decisions.md).


## F1. Company account and AI-generated profile

**What:** a company signs up and enters its website URL. The AI reads the site and drafts a profile, which the user reviews and completes.

**Profile fields:**
- Services and skills
- Sectors served
- Regions where it can work
- Company size and turnover range
- Contract size wanted (min/max)
- Certifications (e.g. ISO 27001, Qualiopi)
- References (past clients)
- Keywords to exclude

**User value:** onboarding takes 2 minutes instead of a long form.

**Acceptance criteria:**
- Given a real company website, a profile draft is ready in under 2 minutes.
- Every field can be edited before saving.
- Fields the website doesn't mention (turnover, certifications) are left empty and marked "to complete". They're never invented.

**Design choices:**
- The profile is generated **in the background** with a "we're building your profile…" status, because the model is slow on CPU. *Trade-off:* the user waits a bit, but the cost stays at €0. ([decision D7](tech-decisions.md))
- The AI only **drafts**; the user **validates**. *Trade-off:* one extra step, but no wrong facts get stored silently.

---

## F2. Nightly tender collection (new and updated)

**What:** every night, a job fetches the new and modified tenders from the BOAMP and TED APIs and saves them in our database.

**User value:** full coverage of what was published, with current deadlines.

**Acceptance criteria:**
- Running the job twice never creates duplicates.
- A modified tender (a "rectificatif") updates the existing record, for example its new deadline.
- If a source is down, the job retries, then resumes from the last successful date the next night.
- Each run logs how many tenders were fetched, created, updated and failed.

**Design choices:**
- **Official APIs only, no scraping in v1.** ([decision D1](tech-decisions.md))
- **Collect all sectors**, tuned for IT. ([decision D2](tech-decisions.md))
- **Upsert by source id**, so updates are handled. ([decision D3](tech-decisions.md))

---

## F3. Tender understanding (AI summary and key facts)

**What:** for each new or updated tender, the AI produces a short summary and extracts the key facts.

**Key facts:**
- What's being bought
- Lots
- Required certifications, minimum turnover and references
- Award criteria and weighting
- Contract duration

**User value:** understanding a tender takes 2 minutes instead of an hour.

**Acceptance criteria:**
- Every summary is 5 lines or fewer, in French.
- Facts that come from the official data (deadline, buyer, region) are **never** taken from the AI.
- When the AI output fails validation, the tender is marked "needs review" instead of storing bad data.
- Extraction accuracy is measured on a hand-labelled set of 30 tenders.//maybe we can use llm evaluation frameworks

**Design choices:**
- **Official fields first, AI only fills the gaps.** *Trade-off:* the AI is used less, but the hard facts are reliable.
- **Each tender is analysed once and cached**, then reused for every company. *Trade-off:* storage space, in exchange for far fewer AI calls.// will we use which databse for caching?

---

## F4. Matching (score, reasons, red flags)

**What:** for each company, the system finds the tenders in our database that fit its profile and scores each one from 0 to 100, with reasons and red flags.

**User value:** a short, ranked list instead of hundreds of irrelevant results.

**Acceptance criteria:**
- Expired tenders and tenders outside the company's regions are never shown.
- Each match has a score, up to 3 reasons and any red flags (e.g. "requires ISO 27001, which you don't have").
- AI matching beats the simple rule-based baseline on the evaluation set.

**Design choices:**
- **3 stages, cheapest first** ([decision D4](tech-decisions.md)):// 3 stages for what ?
  1. Rules: still open, region, contract value.
  2. Semantic similarity, keeping the top N.
  3. The LLM scores the top N and explains its score.

  *Trade-off:* a strong match can be dropped by an early stage, but the cost and time stay small.
- **A rules-only baseline is built first**, so we can prove the AI improves on it.

---

## F5. Match feed (dashboard)

**What:** a page where the logged-in company sees **its own** matches, ranked by score.

**Each card shows:**
- Title, buyer and region
- Days left before the deadline
- Estimated value, or "not stated"
- Score, reasons and red flags
- Links to the official notice and to the buyer platform

**Filters:** deadline, score, region, value.

**User value:** one place to see everything worth looking at.

**Acceptance criteria:**
- A company only ever sees its own matches.
- The page loads in under 1 second. It only reads stored results and never calls the AI live.
- The empty state explains why there are no matches and how to widen the profile.

**Design choices:**
- **Multi-company accounts:** each company logs in to its own space. ([decision D5](tech-decisions.md))
- **All AI results are computed ahead of time** at night. *Trade-off:* matches are up to 1 day old, but the pages are fast and cheap.

---

## F6. Tender detail page

**What:** the full view of one tender: summary, key facts, eligibility, award criteria, lots, why it fits and red flags, plus links.

**User value:** decide "go or no-go" without opening the 40-page notice.

**Acceptance criteria:**
- Every fact shows where it came from: "official data" or "AI-extracted".
- There's always a link to the official source.

---

## F7. Daily email digest

**What:** every morning, each company with new matches receives an email with its top matches, linking to the app.

**User value:** no need to remember to check the app.

**Acceptance criteria:**
- No email is sent when there are no new matches.
- The user can unsubscribe or change how often they receive it.
- A deadline reminder is sent 3 days before the deadline of a match the user saved.

**Design choices:**
- **Daily, not real-time.** *Trade-off:* a few hours' delay, but this fits the nightly batch and matches how people check tenders.

---

## F8. Feedback on matches // this is weAK t THIK IT KIND OF SENTIMENT NALYSIS WHICH IS VERY TRADITIONNAL

**What:** 👍 / 👎 buttons on each match, with an optional reason ("wrong sector", "too big", "region").

**User value:** matching gets better for that company over time.

**Acceptance criteria:**
- Feedback is stored per company and per tender.
- Match precision (the share of 👍) is tracked as the main quality metric.

---

## F9. Demo accounts

**What:** 3 ready-made companies: an IT freelancer, a web agency and an IT consulting firm. Each shows different matches from the same real data.

**User value:** for the portfolio, anyone can see the product working in 30 seconds.

---

## Open questions

- [ ] Minimum score to show a match: 60, or show everything ranked? 50 IS MINMUM SCORE
- [ ] How many matches go in the daily email: top 5 or all?ALL
- [ ] Is the profile one per company, or can a company have several (one per service line)? MAYBE MUTIPLE IF THE COMPANY PROVIDE MULTIPLE SERVICES? BUT MAYBE FOR V2
