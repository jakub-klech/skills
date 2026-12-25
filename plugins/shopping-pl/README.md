# shopping-pl

Two skills that split shopping into choosing and pricing. They are made for the Polish market: Allegro, Polish shops, prices in PLN. The instructions are in English and Claude answers in your language.

| skill | when |
|---|---|
| `product-advice` | "recommend", "which one should I buy", "is it worth it?": compatibility, PL/EU version, independent measurements, known flaws, a recommendation with an alternative |
| `price-search` | "find the cheapest", "how much is it", "build a cart": a table with the delivered price, availability and a link in every row |

## Installation (Claude Code)

```
/plugin install shopping-pl --marketplace mirdion-cmd/claude-skills
```

Older version: `/plugin marketplace add mirdion-cmd/claude-skills`, then `/plugin install shopping-pl@claude-skills`.

## Requirements

| what | for | needed |
|---|---|---|
| Web search in Claude | choosing a model, shop prices | yes |
| An Apify account and the Apify connector | Allegro offers (actor `memo23/allegro-scraper`, paid per row) | for Allegro |
| A shopping list (Jira, Todoist, Notion, a file) | saving decisions, the cart | no |

## Set it up for yourself

Add this to your project instructions or `CLAUDE.md`:

```
Shopping:
- Allegro Smart: yes
- run_limit_usd: 0.10
- no_ask_limit_usd: 0.30
- shopping list: <where it is and how to write to it>
- what I already own: <a file or database with the inventory, optional>
```

The amounts are an example, choose your own. Without limits Claude asks before every paid run.
