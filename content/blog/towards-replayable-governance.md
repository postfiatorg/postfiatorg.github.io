---
title: "Towards Replayable Governance"
date: 2026-11-29T00:00:00Z
draft: true
summary: "Every cryptocurrency has two layers: a ledger anyone can replay, and an organization at its center whose reasoning nobody can. Post Fiat ran its first governance session as a public dialogue with a pinned model, on two independent machines, ending in a recorded decision that anyone can re-run."
author: "Post Fiat"
categories:
  - Governance
tags:
  - Post Fiat
  - Governance
  - Replay
  - Hive
  - Task Node
---

A cryptocurrency is two things at once.

The first is a ledger. Validators run the same software over the same transactions and reach the same result. Anyone can download the history and replay it. If your copy disagrees with theirs, one of you is wrong, and you can find out which. This is the part of crypto that works, and it is the part everyone means when they say "trustless."

The second is an organization. It decides what gets built, which changes are proposed, who is funded, what the priorities are this quarter. It has a name, an office, a payroll and a group chat. None of it is on the chain.

The first layer can be replayed. The second cannot. This post is about the second layer, and about what Post Fiat did this week to start making it replayable.

```mermaid
flowchart TB
  subgraph L2["Layer 2 · the organization at the center"]
    direction LR
    A["Roadmap and priorities"] --- B["What gets proposed"] --- C["Who gets funded"]
  end
  subgraph L1["Layer 1 · the ledger"]
    direction LR
    D["Transactions"] --- E["Validator votes"] --- F["Blocks"]
  end
  L2 -->|"sets the menu"| L1
  L1 -.->|"public, anyone can replay"| R1["Replayable"]
  L2 -.->|"private, no record of reasoning"| R2["Not replayable"]
```

## Every protocol has an organization at its center

Look at any large network and you find one entity that sets its direction.

| Network | The organization at the center | What the public record shows |
| --- | --- | --- |
| XRP Ledger | Ripple Labs | 91 of 113 protocol amendments trace directly to Ripple authorship or definition |
| Solana | Solana Foundation | Its delegation program backs 326 validators, 47% of the validator set |
| BNB Chain | Binance | The token began as the exchange's own, and the exchange launched the chain |
| Hyperliquid | Hyperliquid Labs and the Hyper Foundation | Foundation-run validators held most of the stake when a market was delisted in about two minutes |
| Ethereum | Consensys and the Ethereum Foundation | One company built the dominant wallet, the dominant node service, a layer-2 network and two client implementations |

We measured the first row ourselves. In [Origination Replay](/blog/origination-replay/) we went through every XRP Ledger amendment and asked where it came from. Four in five have direct Ripple Labs evidence: a Ripple author, a Ripple email address, or a scope Ripple defined. Count the amendments that maintain Ripple's own software or serve its institutional business and the share passes nine in ten. Validators do vote, and the vote is real. But they vote on a menu written upstream.

The Solana Foundation's [delegation dashboard](https://solana.org/delegation-dashboard) reports that its program backs close to half of all validators. Hyperliquid's validators [removed a market and force-settled every position](https://blockworks.com/news/hyperliquid-decentralization-validator-put) in March 2025 while foundation-run validators held the majority of stake. Consensys, founded by an Ethereum co-founder, built MetaMask, Infura, Linea, Besu and Teku.

None of this is a scandal. Somebody has to gather people, money and a plan. A protocol with nobody at the center usually goes nowhere. Ripple built the XRP Ledger's entire institutional story, and the network would not exist without it.

The problem is narrower. **The reasoning is off the record.** When Ripple proposes an amendment, there is no public file that says what the company knew, what it weighed, and why it chose this over that. The same is true of a foundation's grant decision or an exchange's listing call. Holders see the output. They never see the argument. They cannot check it, cannot re-run it, and cannot point to the step where it went wrong.

## Two different problems

It helps to keep two ideas apart, because they are usually blurred together.

**Replayable governance** is about votes. Who voted, on what, and how the count came out. On most serious chains this is already solved. Validator votes are public and anyone can recount them.

**A replayable lab** is about reasons. Why was this the proposal? What did the organization at the center believe when it set this priority? This is not solved anywhere.

This post is an argument for the second. Recounting votes on a menu tells you nothing about who wrote the menu. Post Fiat's aim is to make the organization at its own center replayable, starting with its founder.

## What we ran

On 29 November 2026 Post Fiat held its first governance session in public, in Hive Chat on Task Node. Anyone could watch it happen.

It has three parts: a statement of the field, a dialogue, and a decision.

**The statement of the field.** I uploaded a written brief: where trading stands, where listings stand, the state of all ten engineering milestones, and what is going badly. It was pinned to IPFS before the first question, so nobody can later change what the session was told.

**The dialogue.** I asked questions in the public chat. Each question became a packet: the pinned brief, everything said so far in the session, the recent public chat, and my new message. The packet went to a fixed open-weight model, `DeepSeek-V4.1-Flash-1017`, pinned to an exact revision, with fixed settings and a fixed seed.

**The check.** Each packet ran on two separately rented machines, four GPUs each. An answer was published only if all eight GPUs produced exactly the same output, token for token. If the two machines disagreed, nothing was published.

**The decision.** The last packet asked the model to close the session. It returned a record: what was decided, what was corrected, and what would prove the decision wrong.

```mermaid
flowchart TB
  B["Statement of the field<br/>(brief, pinned)"] --> P["Packet<br/>brief + dialogue so far<br/>+ public chat + new message"]
  Q["Founder's message<br/>in public chat"] --> P
  P --> M1["Machine A<br/>4 GPUs"]
  P --> M2["Machine B<br/>4 GPUs"]
  M1 --> C{"All 8 outputs<br/>identical?"}
  M2 --> C
  C -->|"yes"| A["Answer posted in public chat<br/>packet + proof pinned"]
  C -->|"no"| X["Nothing published"]
  A -->|"becomes part of<br/>the next packet"| P
  A --> D["Closing packet:<br/>the decision"]
```

The session ran thirteen questions in ninety-seven minutes. A typical answer was verified about thirty-five seconds after I asked. Every packet and every proof is public. Here are the [first](https://ipfs-testnet.postfiat.org/ipfs/QmSYDTpAjKmMWi1ujGoWoJq8vHmwQH7xFKTXFS2UVdYDLz) and the [last](https://ipfs-testnet.postfiat.org/ipfs/QmRB3KSMuQ7aQ3PgjDbFx1ehHBKyq5SMm3yBRdNrDXhfjk). Each entry carries the hash of the one before it, so the session is a chain of its own.

To replay it, take a packet, run it through the same model revision with the same settings, and compare your output to the published one. You should get the same tokens. If you do not, you have found something worth reporting.

## What it decided

This is the end of the session, as the model wrote it and both machines confirmed it.

> **Decisions recorded**
>
> - **The validator gate is a migration, not recruiting.** Your 53 existing validators are the outside validators. They have keys and machines. You don't need strangers.
> - **The chain is up. The migration isn't built.** Those are different states and only the second one unlocks anything.
> - **Content is deferred, not dropped.** It isn't the binding constraint this week.
> - **Your $420k counts as TVL.** I was wrong to say otherwise. It gets labeled founder-provided, and external TVL is zero.
> - **The fee change holds** until the block-timing question is settled. Merging a wrong assumption into consensus is expensive to unwind.
>
> **Corrections to the packet before it's pinned**
>
> - The RED section is false. The write-ups exist on goodalexander.com. The problem is they aren't linked from the original calls.
> - The $420k is founder capital. It counts as TVL and must be labeled as such wherever it appears.
>
> **Falsifier, on the record:** if the correlated-group cap knocks out most of the 53, this week's build is aimed at the wrong target and this decision was wrong.

Three things in that record are worth noticing.

The model **reversed itself** in public. Early in the session it said the founder's own capital should not count as value locked. I disagreed and gave the reason. It conceded, and the concession is in the record.

The model **corrected the brief**. I had written that follow-up posts on old trade calls did not exist. During the dialogue it came out that they did exist and were simply not linked. The closing record says the brief was wrong, in those words.

The record ends with a **falsifier**: one named condition that would show the decision was a mistake. A roadmap meeting does not end by writing down how it could be wrong.

## Why a dialogue

The format is old. Socrates wrote nothing. What survives are Plato's dialogues: a claim, an objection, a revised claim, another objection. People have been replaying those arguments for twenty-four centuries, and a reader today can still stop at any line and say "that step does not follow."

That is what a dialectic is. It is reasoning carried out as an exchange between two parties, where each step is exposed to the other. Hegel built a philosophy on the idea that understanding advances through contradiction and its resolution. Karl Popper's test for a serious claim was that it names what would refute it. Jürgen Habermas argued that a decision is legitimate when the reasons for it were given in public and could be challenged.

A lab's planning meeting has none of these properties. A recorded dialogue has all of them. Putting a pinned model on the other side adds one more: the second party is the same for everyone. Any holder can take the brief, ask the same question, and see whether they get the same answer. Any holder can also ask a different question and publish what comes back.

## An alternative to voting and to decree

Post Fiat exists to ask what a society run with AI would look like. Our answer so far is that it looks like this: informed dialogues between people and models, kept on a record that anyone can replay.

This is not a claim that the method is right. It is a claim that it is a third option.

- **A democracy** counts preferences. It records who voted and for what. It does not record why, and it does not require anyone to answer an objection.
- **A decree** is how most protocols are run in practice. The organization at the center decides, and announces.
- **A replayable dialectic** records the reasoning itself and lets anyone test it.

Governments are already reaching for the first half of this. Albania appointed an AI system, [Diella](https://time.com/7324934/albania-ai-minister-diella/), to its cabinet in September 2025 to oversee public procurement. The United Arab Emirates set up a [Regulatory Intelligence Office](https://en.aletihad.ae/news/uae/4569345/uae-to-become-first-country-to-utilise-ai-in-writing-laws) in April 2025 to use AI in drafting and amending law. The United Kingdom's ["Humphrey" tools](https://www.resultsense.com/news/2025-10-16-uk-government-ai-tool-saves-75000-days-annual-consultation-analysis/) sorted more than fifty thousand public consultation responses in about two hours. Sweden's prime minister [said he asks a chatbot](https://www.techpolicy.press/when-politicians-mistake-ai-hype-for-strategy/) for second opinions. Taiwan's [vTaiwan](https://www.peoplepowered.org/news-content/digital-participation-case-study-taiwan) process uses language models to summarize citizen deliberation.

Every one of these shares a gap. The public cannot see what the model was told, which model it was, or what it said back. The model is in the room, and the room is still closed. The step Post Fiat takes is to publish all of it: the brief, every prompt, the exact model, every answer, and a proof that two independent machines agree on it.

## Yes, it can be steered

A brief can be slanted. A question can be leading. A founder can ask until he gets the answer he wants.

All of that is true, and all of it is visible. The brief is pinned before the session. Every prompt is published in full. If I leave out a fact, anyone can see it is missing. If I lead the question, anyone can read the question. Anyone can re-run the session with a fairer brief and publish the difference.

In the first session the model caught a false statement in my own brief and wrote the correction into the record. That is the property that matters. Manipulation in a closed room is invisible. Manipulation on a replayable record is evidence.

Later systems can lean on this: independent parties who score briefs for what they omit, competing briefs on the same question, validators who replay sessions as a matter of routine. They all depend on the record existing first.

## "An LLM is not better than a human"

This is the objection every version of this idea gets, so here is the answer.

It is correct, and it is beside the point. Nothing here claims the model is wiser than a person. The claim is that a transparent, replayable dialogue is better for stakeholders than what they have now. What they have now is nothing: no record of the reasoning at the center of the protocols they hold.

The objection compares the new thing to perfection instead of to the alternative. Philosophers call this the nirvana fallacy, or the perfect-solution fallacy. Everyone knows the everyday form of it: "I can't keep to my whole diet, so I may as well have pizza and Coca-Cola every night." A plan that is imperfect on day one is not thereby worse than no plan.

Governance by replayable dialogue is a progression. The first session had one human, one model and one brief. It still produced something no lab in this industry publishes: its reasoning, its reversals, and the condition under which it would be wrong.

## From decision to action

A decision that nobody acts on is a diary entry. The format is **statement of the field, then decision, then action**, and Task Node is where the action lives.

```mermaid
flowchart TB
  S["Statement of the field"] --> G["Dialogue with a pinned model"]
  G --> D["Decision, with a falsifier"]
  D --> W["Work items on Hive boards"]
  W --> T["Network task routing<br/>assigns each to a contributor"]
  T --> E["Evidence submitted<br/>and verified"]
  E --> S2["Next session opens with<br/>what was actually done"]
  S2 --> G
```

Task Node already routes work. Each Hive board keeps a list of what is wanted. Network task routing matches items to contributors, who submit evidence that is verified before any reward is paid. A governance decision is the natural source of that list. "Build the identity tool" is a decision in the record above, and it is also a task somebody can pick up.

The loop closes at the next session, which opens by stating what was done about the last one. Either the work happened or it did not, and that too goes on the record.

Group participation is the next phase. The first session was a dialogue between one founder and one model, with the public chat included as context. Next, validators and contributors take part directly: their objections enter the packet as their own signed messages, and the model has to answer them.

## Scope

- Only the founder can ask questions today.
- The founder writes the brief. It is pinned and public, and it is still one person's account.
- One model was used. A replay needs the same model revision, the same settings and the same class of hardware.
- Proofs are pinned to IPFS. Anchoring each one on the Post Fiat chain comes next.
- Turning decisions into routed tasks is done by hand today.

## The short version

Crypto solved replay for ledgers and left the organizations that steer them in the dark. Votes are public. Reasons are not.

Post Fiat's first governance session was a public dialogue that ended in a decision, a set of corrections, and a statement of what would prove it wrong. Two machines agreed on every word, and anyone can run it again.

That is a small start, and it is more than any lab at the center of a protocol shows its holders today.
