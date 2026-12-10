# Domain Taxonomy — e-commerce decision facets

Used as a controlled vocabulary for the `facet` field at every stage.
Keep this list small. A facet exists only if it would group at least
a handful of pattern cards. When a candidate decision does not fit
any facet, prefer `facet: uncategorized` over inventing a new one —
new facets are added by deliberate edit of this file, not by agent
choice.

## Primary facets (in scope)

### `lead_gen`
Acquiring potential customers before they reach the store. Includes:
content marketing, SEO content strategy (the *strategy*, not the
keyword research itself), partnerships, affiliate programs, referral
mechanics, list-building, lead magnets.

### `keyword_research`
Choosing which queries to target. Includes: seed keyword discovery,
intent classification (informational vs commercial vs transactional),
SERP analysis, cluster construction, gap analysis vs competitors,
choosing between short-tail and long-tail bets.

### `site_build`
Standing up the storefront infrastructure. Includes: platform choice
(Shopify vs WooCommerce vs custom), theme selection, information
architecture, navigation, search, internal linking, page speed
investments, mobile/responsive decisions, headless vs monolithic.

### `product_page`
The PDP itself as the conversion surface. Includes: photography and
video, copy structure, social proof placement, scarcity / urgency
mechanics, variant selectors, cross-sell modules, reviews integration,
above-the-fold layout, schema markup.

### `pricing`
Setting and changing prices. Includes: anchoring, decoy options,
bundles, discount cadence, free-shipping thresholds, regional pricing,
psychological price points, subscription vs one-off framing.

### `ads_channels`
Paid acquisition. Includes: channel mix (Meta vs Google vs TikTok vs
podcast), creative testing cadence, attribution and measurement,
audience and lookalike construction, budget allocation across the
funnel, when to pause / scale.

### `logistics`
Getting product to the customer. Includes: supplier selection, MOQ
negotiation, 3PL vs self-fulfillment, packaging choices, shipping
policy and rate cards, returns handling, international fulfillment,
inventory planning.

### `cac_ltv`
Unit economics decisions that span channels and time. Includes:
allowable CAC by cohort, payback period targets, when to invest in
retention vs acquisition, subscription retention mechanics, win-back
campaigns, lifecycle email/SMS.

## Cross-cutting tags (not facets)

Tags can co-occur on any decision regardless of facet. Examples:
`first_year`, `bootstrapped`, `vc_backed`, `solo_founder`, `b2c`,
`b2b`, `dtc`, `marketplace`, `dropship`, `private_label`, `digital`,
`physical`, `subscription`, `crisis_response`, `seasonal`,
`geo_local`, `geo_global`.

## What does **not** become a facet

Avoid splitting at this level — they belong as tags or as facets
deferred until pattern density justifies them:

- Customer support / CX — start as a tag on `logistics` and split
  out only if it grows.
- Tax / accounting / legal — out of scope; refer to specialist sources.
- Team / hiring decisions — out of scope; not an operator-of-the-store
  facet.
- Brand identity — too abstract for pattern extraction; observable
  consequences land in `product_page`, `ads_channels`, or `lead_gen`.

## How to evolve this taxonomy

1. Run the pipeline through C with current facets.
2. Inspect `uncategorized` decisions in B. If a coherent cluster
   emerges with ≥ 5 distinct sources, propose a new facet here.
3. Update this file *first*, then re-run C with the new facet
   available.

Do not let agents add facets autonomously. The facet list is
load-bearing for retrieval at stage D.
