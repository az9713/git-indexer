# Semantic GitHub Repo Composer - Project Ideas Tracker

> Living document tracking ideas, decisions, and evolution of the project concept.
> Last updated: 2026-01-15

---

## Table of Contents
- [Origin & Inspiration](#origin--inspiration)
- [Core Concept](#core-concept)
- [Critical Reframe: Pull vs Push](#critical-reframe-pull-vs-push)
- [Product Ideas (Push Model)](#product-ideas-push-model)
- [Product Ideas (Pull Model) - Superseded](#product-ideas-pull-model---superseded)
- [Current Direction](#current-direction)
- [Open Questions](#open-questions)
- [Parking Lot](#parking-lot)
- [Decision Log](#decision-log)

---

## Origin & Inspiration

### Source Material
- **Article**: "Software's YouTube Moment is Happening" by a16z
- **URL**: https://www.a16z.news/p/softwares-youtube-moment-is-happening
- **Saved conversation**: `docs/Google Gemini.mhtml`

### Key Insight from Article
Software creation is undergoing democratization similar to YouTube's effect on video. The value accrues at the **composition layer** - dynamically combining micro-tools to solve specific problems.

### The "Neural App Store" Concept (from article)
> "Research and architect a 'Neural App Store' or 'Runtime Browser.' This system shouldn't just list apps; it should dynamically instantiate and merge micro-tools based on user intent."

---

## Core Concept

### Original Idea: "Semantic GitHub Repo Birther"

An application that:
1. **Searches** GitHub for high-quality repos
2. **Selects** N repos (N=2,3...) based on semantic relevance
3. **Generates** new app ideas by combining selected repos
4. **Develops** a new app based on the synthesized idea(s)

All steps autonomous but subject to developer approval.

### Refined Direction: "Autonomous Discovery + Human-Guided Synthesis"

After initial discussion, we narrowed scope to focus on:
- **Autonomous**: Discovery, quality assessment, compatibility analysis
- **Human-guided**: Idea selection, architecture decisions, actual development

This reduces risk of generating garbage while preserving the core value proposition.

---

## Critical Reframe: Pull vs Push

### The Problem with Pull-Based Approaches

Initial product ideas (Repo Radar, Frankenstein, Chimera, Darwin) all assumed a **PULL model**:
- User comes with an idea/query
- System responds with matches/suggestions

**This has a fundamental flaw:**
- Users don't know what they don't know
- Users are trapped in their domain/language silos
- A user may not even be aware of concepts like "CLI tool" or "dotfiles"
- The most valuable discoveries are things you **couldn't have searched for**

### The Paradigm Shift

| Aspect | Pull Model (Old) | Push Model (New) |
|--------|------------------|------------------|
| **User input** | Query string | Profile / browsing / nothing |
| **System role** | Search engine | Serendipity engine |
| **Value** | Find what you're looking for | Discover what you couldn't articulate |
| **Metaphor** | Google | TikTok / Netflix / Spotify Discover |
| **Core loop** | Query → Results | Generate → Present → Filter |
| **User's job** | Formulate good queries | Recognize good ideas |

### Key Insight
> "We cannot passively wait for the user to input an idea. Even if the user has some good ideas, we want to help them get out of their mental silos."

The system should **expand the user's worldview**, not just answer their questions.

---

## Product Ideas (Push Model)

### Concept A: "The Adjacent Possible" Browser

**Status**: Active candidate

**What it is**: Users browse a **capability space** and discover combinations at intersections - no search required.

**Key Features**:
- Visual map of capability domains
- Intersection highlighting between domains
- Gap identification at intersections
- "Random intersection" exploration mode

**Interface Concept**:
```
┌─────────────────────────────────────────────────────────────┐
│  CAPABILITY SPACE EXPLORER                                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  You're viewing: [Data Transformation] ∩ [Browser Automation]
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                 DATA TRANSFORMATION                  │   │
│  │    pandas ─── polars ─── dbt ─── dagster            │   │
│  │         \         \       /        /                 │   │
│  │          \         \     /        /                  │   │
│  │           ●═══════════●═════════●  ← INTERSECTION   │   │
│  │          /         /     \        \                  │   │
│  │         /         /       \        \                 │   │
│  │  playwright ─ puppeteer ─ selenium ─ browser-use    │   │
│  │                 BROWSER AUTOMATION                   │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  💡 INTERSECTION INSIGHT:                                   │
│  "Web scraping → structured data pipelines"                 │
│  No dominant solution exists. 3 partial attempts found.     │
│                                                             │
│  [Explore this gap] [Show me another intersection] [Random] │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Value Prop**: Discover territories you didn't know existed by navigating, not searching.

**Why Push**: User doesn't need to formulate a query. They explore and stumble upon opportunities.

**Estimated MVP Effort**: 6-10 weeks

**Defensibility**: High (capability taxonomy + intersection analysis is hard to replicate)

---

### Concept B: "Infinite Scroll of Software Ideas"

**Status**: Active candidate

**What it is**: A TikTok-style feed that continuously generates repo combination ideas. User swipes/scrolls, saves interesting ones.

**Key Features**:
- Continuous generation of combination ideas
- Swipe-based filtering (save / dismiss)
- Feasibility & novelty scoring
- Personalization based on saved ideas over time
- "Deep dive" expansion on any idea

**Interface Concept**:
```
┌─────────────────────────────────────────────────────────────┐
│  🧬 IDEA FEED                              [Settings] [Saved]│
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  COMBINATION #4,291                                  │   │
│  │                                                      │   │
│  │  sqlite + htmx + tailwind                           │   │
│  │                                                      │   │
│  │  "Single-file full-stack apps"                      │   │
│  │                                                      │   │
│  │  What if you could ship a complete web app as ONE   │   │
│  │  SQLite file with embedded HTML templates?          │   │
│  │                                                      │   │
│  │  Gap: No tool makes this trivial today.             │   │
│  │  Closest: Datasette (but read-only)                 │   │
│  │                                                      │   │
│  │  Feasibility: ████████░░ 80%                        │   │
│  │  Novelty:     ██████░░░░ 60%                        │   │
│  │                                                      │   │
│  │  [💾 Save] [👎 Not interesting] [🔍 Deep dive]      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│                         ↓ scroll for more                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Value Prop**: The system is the creative engine. User's job is to filter, not ideate.

**Why Push**: Zero user input required. Ideas come to you.

**Estimated MVP Effort**: 4-8 weeks

**Defensibility**: Medium (algorithm quality + idea database is differentiator)

---

### Concept C: "What Do These Have in Common?" Game

**Status**: Active candidate

**What it is**: Gamified creativity tool. Shows 3 random repos, challenges user to imagine combinations, then reveals AI's synthesis.

**Key Features**:
- Random repo triplet generation
- User ideation prompt
- AI-generated combination reveal
- Comparison of user vs AI ideas
- Leaderboard / streak mechanics (optional)
- "Use this idea" export path

**Interface Concept**:
```
┌─────────────────────────────────────────────────────────────┐
│  🎲 COMBINATION CHALLENGE                                   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Today's repos:                                             │
│                                                             │
│  1. whisper.cpp - Speech-to-text in C++                    │
│  2. ollama - Run LLMs locally                              │
│  3. obsidian-git - Sync Obsidian vaults with Git           │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ What could you build with these?                     │   │
│  │                                                      │   │
│  │ [Your idea here...]                                  │   │
│  │                                                      │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  [Submit my idea] [Show AI's idea] [Skip / New repos]      │
│                                                             │
│  ────────────────────────────────────────────────────────  │
│  🏆 Your streak: 7 days                                     │
│  💡 Ideas generated: 23                                     │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**After reveal:**
```
┌─────────────────────────────────────────────────────────────┐
│  YOUR IDEA                    │  AI'S IDEA                  │
│  ─────────────────────────────│─────────────────────────────│
│  "Voice notes that auto-sync  │  "Voice-to-knowledge-graph  │
│  to Obsidian with AI          │  pipeline: speak thoughts,  │
│  summaries"                   │  LLM extracts entities,     │
│                               │  auto-links in Obsidian"    │
│                               │                             │
│  [Build yours] [Build AI's] [Merge ideas] [New challenge]  │
└─────────────────────────────────────────────────────────────┘
```

**Value Prop**: Gamification forces creative thinking. Can't stay in your silo with random ingredients.

**Why Push**: Random repos break user out of their mental model.

**Estimated MVP Effort**: 3-6 weeks

**Defensibility**: Low (easily cloned) but high engagement potential

---

### Concept D: "Start From What You Use"

**Status**: Active candidate

**What it is**: User connects GitHub profile. System analyzes their stars/repos and shows "one hop away" possibilities they haven't discovered.

**Key Features**:
- GitHub OAuth integration
- Star/repo analysis to infer interests
- "You know X, but not Y" recommendations
- Unexplored territory identification
- Personalized gap analysis
- "People like you also starred" social signal

**Interface Concept**:
```
┌─────────────────────────────────────────────────────────────┐
│  🌐 YOUR EXTENDED GRAPH                                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Based on your 47 starred repos, you seem interested in:   │
│  [Python] [CLI tools] [Data viz] [Automation]              │
│                                                             │
│  YOU KNOW ABOUT          YOU MIGHT NOT KNOW ABOUT          │
│  ──────────────          ────────────────────────          │
│  click (CLI)        →    typer (modern click alternative)  │
│  matplotlib         →    plotly + dash (interactive)       │
│  requests           →    httpx (async) + respx (mocking)   │
│                                                             │
│  🔮 UNEXPLORED TERRITORIES (based on your graph):          │
│                                                             │
│  "Your tools are all Python CLI. But your workflow could   │
│   benefit from TUI frameworks. You've never starred any."  │
│                                                             │
│   → textual, rich, blessed - [Explore TUI space]           │
│                                                             │
│  "You do data viz but no dashboarding. Gap?"               │
│                                                             │
│   → streamlit, gradio, panel - [Explore dashboards]        │
│                                                             │
│  🧬 COMBINATION OPPORTUNITIES FROM YOUR STACK:             │
│                                                             │
│  "Your starred repos pandas + click + rich could combine   │
│   into: CLI data exploration tool with beautiful output"   │
│                                                             │
│   No dominant solution exists. [Explore this gap]          │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**Value Prop**: Personalized expansion - starts from what you know, guides you to what you don't.

**Why Push**: System proactively identifies your blind spots. You don't ask; it tells you.

**Estimated MVP Effort**: 5-8 weeks

**Defensibility**: Medium (personalization quality + GitHub data access)

---

## Product Ideas (Pull Model) - Superseded

> **Note**: These ideas were developed before the Pull→Push reframe. They may still have value as features within a Push-based product, but are no longer primary candidates for V1.

### Idea 1: Repo Radar (Discovery-First CLI)

**Status**: ⚠️ Superseded by Push model concepts

**What it is**: CLI/TUI that acts like "smart GitHub search" for developers starting projects.

**Limitation identified**: Requires user to formulate query like `repo-radar "build a CLI tool for managing dotfiles"`. User may not know to ask this.

**Potential reuse**: Could be a secondary "search mode" within Concept A or D.

<details>
<summary>Original details (click to expand)</summary>

**Key Features**:
- Semantic search beyond keywords
- Clusters results by "approach" (not just relevance)
- Identifies gaps in existing solutions
- Compares repos side-by-side

**Workflow**:
```
$ repo-radar "build a CLI tool for managing dotfiles"
→ Finds 47 repos
→ Clusters into 3 approaches (symlink-based, git-based, declarative)
→ Identifies gap: "No tool combines X's templating with Y's git integration"
```

**Value Prop**: Saves hours of "awesome-list spelunking"

**Estimated MVP Effort**: 2-4 weeks

</details>

---

### Idea 2: Frankenstein (Synthesis Proposal Generator)

**Status**: ⚠️ Superseded but valuable as downstream feature

**What it is**: Tool that takes 2-3 repos and generates a "combination thesis" document.

**Limitation identified**: Requires user to already know which repos to combine.

**Potential reuse**: Excellent "deep dive" feature after user discovers combination via Push model.

<details>
<summary>Original details (click to expand)</summary>

**Key Features**:
- Analyzes repo capabilities and interfaces
- Generates architecture proposal (NOT code)
- License compatibility checking
- Integration point identification
- Starter scaffold generation

**Workflow**:
```
$ frankenstein combine langchain prisma fastapi
→ Analyzes all three repos
→ Outputs: "Persistent AI Agent Framework" proposal
→ Identifies integration points
→ Generates schema.prisma + main.py scaffold
```

**Value Prop**: The "hard thinking" of how to combine is done for you

**Estimated MVP Effort**: 4-8 weeks

</details>

---

### Idea 3: Chimera (Capability Index + Query Engine)

**Status**: ⚠️ Superseded as standalone product; core infrastructure for Push concepts

**What it is**: Searchable database indexing repos by *capabilities*, not keywords.

**Reuse**: The capability index is **essential infrastructure** for Concepts A, B, C, D. Not a product itself, but the engine underneath.

<details>
<summary>Original details (click to expand)</summary>

**Index Schema Concept**:
```yaml
repo: langchain
capabilities:
  - llm_orchestration
  - prompt_templating
  - agent_loops
inputs: [text, llm_config, tools]
outputs: [text, structured_data]
integrates_with: [openai, anthropic, pinecone]
```

**Value Prop**: "Google for building software" - semantic search over capabilities

**Estimated MVP Effort**: 8-16 weeks

</details>

---

### Idea 4: Darwin (Evolutionary Repo Watcher)

**Status**: ⚠️ Partially superseded; trend-watching aspect still valuable

**What it is**: Background agent watching GitHub trends, proactively suggesting "offspring" ideas.

**Overlap**: Similar to Concept B but more passive/email-digest style.

**Potential reuse**: Could power the "trending" or "hot combinations" section in Concept B.

<details>
<summary>Original details (click to expand)</summary>

**Key Features**:
- Monitors trending repos weekly
- Identifies complementary pairs/triples
- Generates "offspring" combination ideas
- Rates gap confidence (HIGH/MEDIUM/LOW)

**Output Example**:
```
🧬 EMERGING OPPORTUNITY
Parents: browser-use (★48k) + mem0 (★23k)
Offspring: "Persistent Web Agent"
Gap confidence: HIGH
```

**Value Prop**: Surface opportunities before they're obvious

**Estimated MVP Effort**: 6-12 weeks

</details>

---

## Current Direction

### Recommended Approach

**Primary candidates (Push Model)**:
- **Concept A**: Adjacent Possible Browser - highest defensibility, visual exploration
- **Concept B**: Infinite Scroll Feed - most engaging, lowest friction
- **Concept C**: Combination Challenge Game - most viral potential, easiest MVP
- **Concept D**: Start From What You Use - most personalized, requires GitHub OAuth

**Infrastructure needed for all**:
- Capability index (from Chimera concept)
- Combination generation engine
- Quality/feasibility scoring

**Downstream features (from Pull Model)**:
- Frankenstein-style "deep dive" synthesis proposals
- Repo Radar-style search for users who DO have specific queries

### Key Decisions Needed
- [ ] Which Push concept to build first (A, B, C, or D)?
- [ ] Web app vs CLI vs mobile?
- [ ] Build capability index first or MVP without it?
- [ ] Target user persona?
- [ ] Open source vs commercial?

---

## Open Questions

### Technical
1. **Capability Taxonomy**: How to define the "capability space" for Concept A?
   - Manual curation vs automated extraction?
   - How many capability domains?
   - How to handle overlaps?

2. **Combination Generation**: How to generate non-obvious combinations?
   - Random pairing?
   - Embedding similarity?
   - LLM-based reasoning?

3. **Quality Signals**: How to define "high quality" repos beyond stars?
   - Code quality metrics (test coverage, linting)
   - Maintenance signals (issue response time, PR merge rate)
   - Documentation quality
   - Dependency health

4. **Feasibility Scoring**: How to estimate if a combination is actually buildable?
   - License compatibility
   - Language/framework compatibility
   - API surface overlap

### Product
1. **User Persona**: Who is the primary user?
   - Indie hacker looking for project ideas?
   - Developer wanting to expand skills?
   - VC/founder looking for gaps in market?
   - Hobbyist wanting creative challenges?

2. **Engagement Model**: How do we keep users coming back?
   - Daily/weekly digest?
   - Gamification (Concept C)?
   - Saved ideas / project tracking?

3. **Differentiation**: What makes this better than:
   - Asking ChatGPT/Claude "give me project ideas"?
   - Browsing GitHub Trending?
   - Reading Hacker News?

### Business
1. **Monetization**: Open source? Freemium? Enterprise?
2. **Data**: Can we access GitHub API at scale? Rate limits?

---

## Parking Lot

*Ideas that surfaced but aren't immediately actionable*

1. **"Function Signature Indexing"** (from Gemini conversation)
   - Index repos by their function signatures
   - Enable "find me something that takes X and returns Y"
   - Related to Chimera but more granular

2. **"Disposable Software" Philosophy**
   - Generate apps from scratch rather than maintain
   - "Code is trash; only the execution result matters"
   - Could influence how we think about generated scaffolds

3. **Integration with AI Coding Tools**
   - Output directly to Cursor/Claude Code/Copilot
   - "Here's the plan, now implement" workflow

4. **Community/Marketplace Angle**
   - Users share their successful combinations
   - "Recipes" that others can fork
   - Social proof for good combinations

5. **"Collision Detection"** - alert when two trending repos could combine
   - Real-time monitoring for emerging opportunities

---

## Decision Log

| Date | Decision | Rationale | Alternatives Considered |
|------|----------|-----------|------------------------|
| 2026-01-15 | Narrow scope to "autonomous discovery + human-guided synthesis" | Full autonomous development too ambitious for V1; high risk of generating garbage | Full autonomy, pure discovery tool |
| 2026-01-15 | Created this tracking document | Prevent ideas from falling through cracks | - |
| 2026-01-15 | **Reframe from Pull to Push model** | Users don't know what they don't know; can't assume they have ideas to search for; need to expand their worldview, not just answer queries | Keep Pull model, hybrid approach |

---

## Next Steps

1. [ ] Decide on V1 product direction (Concept A, B, C, or D)
2. [ ] Define target user persona
3. [ ] Decide on capability index approach (build first vs MVP without)
4. [ ] Sketch technical architecture for chosen concept
5. [ ] Identify MVP feature set
6. [ ] Create implementation plan

---

## References

- [Original a16z Article](https://www.a16z.news/p/softwares-youtube-moment-is-happening)
- [Gemini Conversation](./Google%20Gemini.mhtml)
