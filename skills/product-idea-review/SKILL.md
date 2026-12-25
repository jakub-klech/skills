---
name: product-idea-review
description: "Quick review of a single product or side income idea (app, actor, plugin, SaaS): criteria, competition where it is sold, killer questions, a verdict with a test."
metadata:
  version: 2.0.0
---

# Product idea review

Use this when the user throws in a single idea for a product or a side income ("what about an app for X?", "maybe an actor for Y?", "analyze Z again"). The goal is a verdict in 20-30 minutes and 3-6 searches, without full research.

Do not use it for: a broad search for niches (a task for in-depth research), reviews of requirements and PRDs, technical decisions during a build.

Be concrete, with numbers and links. Write things to do as `- [ ]` checklists.

## Step 0. Was this reviewed before

Read the list of rejected and parked ideas if the user keeps one (for example `docs/ideas/`), or search earlier conversations for the name of the idea.

- A rejected idea: do not review it again unless there is a new fact or the user explicitly asks for another analysis. Then start with what has changed.
- A parked idea: check its "condition for return".
- Give criticism once, on the merits. After the user decides, carry it out and do not go back to advising against it, unless a new concrete fact appears.

## Step 1. The user's fixed criteria

Read the criteria from the project instructions or from `idea-criteria.md`. If they do not exist, ask for the table once, in one message, and offer to save it:

| criterion | example |
|---|---|
| time per week and mode of work | 5-10 h, an intensive start, then maintenance |
| what the user does not want to do | active selling, audience building, training |
| who handles payments and VAT | the platform or a Merchant of Record |
| profitability reference | hourly rate from the main job |
| market and platforms | home country and EU, web yes, native iOS no |
| contractual limits | non-compete with the employer (to be checked in the contract, do not speculate about its content) |

Check the idea against each item and write down which ones it breaks.

## Step 2. Can the results be tested

The question is "can the user verify the results on their side?", not "would they be a user themselves". One of these is enough:

- the rules come from a regulation or specification and test data with an expected result can be built,
- there is an independent source to compare with,
- the user has their own data to run the product on.

An idea does not drop out because the user is not its audience. Note the lack of personal use separately, as weaker insight into customer needs, not as a reason to reject.

## Step 3. Competition counted where it is sold

Take numbers from the listing, not from articles:

- Apify Store: number of actors in the niche, total and monthly users, price, last change.
- Atlassian Marketplace, Shopify, app stores, Chrome Web Store: installs, ratings, number of reviews, price.
- Outside marketplaces: finished consumer products and features built into large systems (for example invoicing systems, ERP).

Tell supply from demand. Many actors with zero users mean no demand, not a free niche. Also check whether the supposed differentiator is already standard with the big players.

Read reviews and feature request threads if there are any. One quote with a date is worth more than a general "there is demand".

## Step 4. Killer questions

Answer each one briefly:

1. Will the platform owner or a big player add it natively within 12 months?
2. Will a general AI assistant with memory and connectors do it for free?
3. Does the data source forbid it in its terms (aggregation, scraping, redistribution)? Check the terms and robots.txt, do not assume.
4. Does the product require handing sensitive data or credentials to a solo developer (tokens, access to invoices)?
5. Does the result contain personal data?
6. What is the moat and how long will it hold? "I add an LLM" is not a moat.
7. Who pays, and how much do they pay today for the closest substitute?
8. How will the income be taxed in the user's country? Do not give a rate from memory, mark it as a question for an accountant.
9. Is there a hard deadline or a change that opens a window (regulation, migration, product withdrawal)? For regulations check transitional provisions and periods without enforcement, not only the effective date.
10. If the product touches legal compliance: does it support or certify? Certifying is out.

## Step 5. The math

Give an estimate, not a promise:

- start-up effort in hours and maintenance in hours per month,
- monthly revenue in three scenarios after 12 months with explicit assumptions (paying customers, price, churn),
- how many paying customers it takes to reach 100 USD per month,
- the effective hourly rate in the base scenario against the reference from step 1.

Subtract the creator's costs (compute, state writes, model APIs) before you give a take-home amount.

## Step 6. Verdict

One of four, at the start of the answer:

- **BUILD**: only when there is evidence of demand from the place of sale.
- **TEST**: the cheapest test in 1-2 weeks with a numeric threshold and a give-up threshold.
- **PARK**: with a condition for return.
- **REJECT**: with one sentence of reason and what would have to change.

Answer format:

1. The verdict and one sentence of justification.
2. What was checked, with links. Mark [F] fact from a source, [I] inference, [NV] not verified.
3. Which criteria from step 1 the idea breaks.
4. Answers to the killer questions, only the relevant ones.
5. The math.
6. The test with a threshold or the condition for return.
7. A ready entry for the right project file (a new idea file, a row among the rejected or an item among the side ideas). Do not change project files without approval.

If the idea is a variant or a module of an existing one, say so plainly and suggest merging them instead of a separate product.

## When to suggest in-depth research

When data on demand is still missing after step 3 and the idea has passed the criteria and killer questions. The research request should contain:

- the full context of the user's limits and the list of ideas already rejected,
- an instruction: narrow the scope but verify it fully from the right source; do not leave large areas unverified,
- a link and a date for every number, labels for facts and inference, a flag on sources that have an interest in overstating,
- a validation test with a threshold and an honest assessment of the probability,
- the result in the user's language.

## Antipatterns (all of them have happened)

- Judging a market by articles instead of listing numbers.
- Rejecting an idea because the user would not use it, instead of asking whether results can be verified.
- Treating as a moat a feature the big players already have.
- Comparing scores from different research runs that had different criteria.
- Giving gross revenue as the creator's income.
- Promising a feature in the product description that the mechanism does not deliver.
- Partial verification presented as certain. Mark what was not checked as [NV].
- Going back to advising against it after the user's decision, without a new fact.
- Suggesting training, courses or consulting as a "better alternative".
