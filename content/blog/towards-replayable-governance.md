---
title: "Towards Replayable Governance"
date: 2026-11-29T00:00:00Z
draft: true
summary: "Every cryptocurrency has two layers: a ledger anyone can replay, and an organization at its center whose reasoning nobody can. Post Fiat ran its first governance session as a public dialogue with a pinned model, then replayed all thirteen answers on different machines. Every output matched."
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

The first layer can be replayed. The second cannot. This post is about the second layer, and about what Post Fiat did this week to start making it replayable. I am Post Fiat's founder. Where this post says "I", the questions and the brief are mine.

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
| Hyperliquid | Hyperliquid Labs and the Hyper Foundation | Foundation-run validators held most of the stake when a market was delisted in minutes |
| Ethereum | Consensys and the Ethereum Foundation | One company built the dominant wallet, the dominant node service, a layer-2 network and two client implementations |

We measured the first row ourselves. In [Origination Replay](/blog/origination-replay/) we went through every XRP Ledger amendment and asked where it came from. Four in five have direct Ripple Labs evidence: a Ripple author, a Ripple email address, or a scope Ripple defined. Count the amendments that maintain Ripple's own software or serve its institutional business and the share passes nine in ten. Validators do vote, and the vote is real. But they vote on a menu written upstream.

The Solana Foundation's [delegation dashboard](https://solana.org/delegation-dashboard) reports that its program backs close to half of all validators. Hyperliquid's validators [removed a market and force-settled every position](https://blockworks.com/news/hyperliquid-decentralization-validator-put) in March 2025 while foundation-run validators held the majority of stake. One [account of the incident](https://rekt.news/hyperliquidate2) puts the vote at about two minutes. Consensys, founded by an Ethereum co-founder, built MetaMask, Infura, Linea, Besu and Teku.

None of this is a scandal. Somebody has to gather people, money and a plan. A protocol with nobody at the center usually goes nowhere. Ripple built the XRP Ledger's entire institutional story, and the network would not exist without it.

The problem is narrower. **The reasoning is off the record.** When Ripple proposes an amendment, there is no public file that says what the company knew, what it weighed, and why it chose this over that. The same is true of a foundation's grant decision or an exchange's listing call. Public proposal forums show the debate once a proposal exists. They do not show how the organization chose what to propose. Holders see the output. They cannot check the argument behind it, cannot re-run it, and cannot point to the step where it went wrong.

## Two halves of governance

When people say "governance" in crypto they usually mean the vote. The vote is only the visible half.

**Replayable votes.** Who voted, on what, and how the count came out. On most serious chains this half is solved. Validator votes are public and anyone can recount them.

**A replayable lab.** Why was this the proposal? What did the organization at the center believe when it set this priority? No major protocol publishes this in a form that can be re-run.

Put it in one line: **the XRP Ledger has an amendment process. Ripple does not.** The ledger's changes go through a public vote. The company's choice of what to build and propose goes through no public process at all. The same holds for every row in the table above.

Governance is both halves. The industry replays the first and calls the job done. Recounting votes on a menu tells you nothing about who wrote the menu. So the title of this post says "towards": replayable governance is not reached until the lab is replayable too.

That second half is the subject here. What Post Fiat is building is the equivalent of making Ripple, the company, replayable. The comparison in this post is never with a ledger's vote. It is with the meeting inside the company that decided what would be put to a vote. Post Fiat holds that meeting in public, starting with its founder.

## What we ran

On 29 November 2026 Post Fiat held its first governance session in public, in Hive Chat on Task Node. Anyone could watch it happen.

It has four parts: a statement of the field, a dialogue, a check, and a decision.

**The statement of the field.** I uploaded a written brief: where trading stands, where listings stand, the state of all ten engineering milestones, and what is going badly. It was pinned to IPFS before the first question, so nobody can later change what the session was told. When the dialogue finds an error in the brief, the brief is not edited. The correction goes into the closing record, and the next session's brief starts from it.

**The dialogue.** I asked questions in the public chat. Each question became a packet: the pinned brief, everything said so far in the session, the recent public chat, and my new message. The packet went to a fixed open-weight model, `DeepSeek-V4.1-Flash-1017`, pinned to an exact revision, with fixed settings and a fixed seed.

**The check.** Each packet ran on two separate machines, rented from two different hosts in a GPU marketplace. Each machine has four GPUs, and each GPU holds its own full copy of the model and answers on its own. An answer was published only if all eight copies produced exactly the same output, token for token. If any copy disagreed, nothing was published.

**The decision.** The last packet asked the model to close the session. It returned a record: what to do, what was decided, what was corrected, and what would prove the decision wrong.

```mermaid
flowchart TB
  B["Statement of the field<br/>(brief, pinned)"] --> P["Packet<br/>brief + dialogue so far<br/>+ public chat + new message"]
  Q["Founder's message<br/>in public chat"] --> P
  P --> M1["Machine A<br/>4 copies of the model"]
  P --> M2["Machine B<br/>4 copies of the model"]
  M1 --> C{"All 8 outputs<br/>identical?"}
  M2 --> C
  C -->|"yes"| A["Answer posted in public chat<br/>packet + proof pinned"]
  C -->|"no"| X["Nothing published"]
  A -->|"becomes part of<br/>the next packet"| P
  A --> D["Closing packet:<br/>the decision"]
```

The session ran thirteen questions in ninety-seven minutes. A typical answer was checked and posted about thirty-five seconds after I asked. Every packet and every proof is public and addressed by its content hash, so any IPFS gateway serves the same file. Here are the [first](https://ipfs-testnet.postfiat.org/ipfs/QmSYDTpAjKmMWi1ujGoWoJq8vHmwQH7xFKTXFS2UVdYDLz) (`QmSYDTpAjKmMWi1ujGoWoJq8vHmwQH7xFKTXFS2UVdYDLz`) and the [last](https://ipfs-testnet.postfiat.org/ipfs/QmRB3KSMuQ7aQ3PgjDbFx1ehHBKyq5SMm3yBRdNrDXhfjk) (`QmRB3KSMuQ7aQ3PgjDbFx1ehHBKyq5SMm3yBRdNrDXhfjk`). Each entry carries the hash of the one before it, so the session is a chain of its own.

### What the check proves, and what it leaves to you

The check proves one thing: **this packet, given to this model, produces these words.** Nobody edited an answer after it was generated, and no single GPU host could have substituted a different one.

It guards against a faulty or dishonest host. It does not guard against the organizer. Post Fiat rented both machines and assembled every packet.

There is a sharper point. Because the model is open and every setting is fixed, I could run a question privately, see the exact answer, and ask in public only the wording that comes out well. The public chat shows what I asked, not what I might have tried first. Two things stand against that today. Every message I sent is a signed, timestamped post that anyone could watch arrive, including the ones that did not go my way. And the brief and every packet are public, so anyone can put their own questions to the same brief and publish answers I would not have chosen. The full fix is to stop letting one person pick the questions, which is the group phase described below.

And it does not prove the reasoning is good, or that the brief was fair. Those are judgments, and the record exists so that anyone can make them. That is the whole difference from a closed room. You cannot judge reasoning you are not allowed to read.

**Who decides.** The model does not rule. I decide, and I am the one accountable. What changes is that my decision now sits next to the reasoning it came from, and the next session opens by stating what was done about it.

**What a replay needs.** Each pinned file holds the complete prompt, including the chat context, so nothing has to be reconstructed. The published setup is:

- model `deepseek-ai/DeepSeek-V4.1-Flash-1017`, revision `1bae0e1088993b9b82de08f59de5be5a34e42170`;
- inference engine `inferencekey/deepinfer-sm100-cu132`, revision `6c4ae0ee7c49502a09241faf4abbc515ce4fe17a`;
- temperature zero, seed `438916795`;
- four NVIDIA B200 GPUs per machine.

**We replayed it on different machines.** After the session closed and its two machines were released, we rented two more, each from a different owner than either original and from each other. We gave them only the thirteen prompts taken from the published proof files. All 104 outputs (thirteen questions, four model copies, two machines) matched the published hashes exactly. The [replay report](/benchmarks/governance-session1-replay-20261129/replay-report.json) lists every machine, GPU and hash.

| | Machines | Owners | Outputs matching the published record |
| --- | --- | --- | --- |
| Live session | 2 | 2 | 104 of 104 |
| Replay afterwards | 2 different | 2 different | 104 of 104 |

So the record has now been produced on four machines from four owners. Post Fiat still did the renting. A replay by someone else, on machines we never touch, is the next milestone, and the list above is everything they need.

## A transcript is not replayable

The obvious objection is that a lab could get the same result by publishing its meeting notes. It could not, and the reason is the whole point of this post.

A transcript is a claim about what happened. You cannot run it again. If a line was cut, softened or added afterwards, nothing in the transcript tells you. You are back to trusting whoever published it, which is exactly the position holders are in today.

A replayable record checks itself. Take the published prompt, run it through the published model, and you get the published answer or you do not. One changed word in the record shows up as a different hash. Nobody has to be believed.

That is the difference between a bank statement and a ledger. The statement is the bank's account of what happened. The ledger is something you run yourself. Crypto exists because the second is better than the first.

It also means the record does not end when the session does. A transcript can only be read. This can be asked. Anyone can put a question to the same brief and the same model and get an answer with the same standing as any answer the founder got. The founder cannot get one answer and a holder another.

So this is a new governance primitive, and it works as a social contract:

- **Before a decision,** everyone knows what the organization's reasoning will be held against: this brief, this model, these settings.
- **After a decision,** anyone can test it. Take the brief, ask whether the decision follows, and publish what comes back.
- **When someone suspects steering,** they can ask the question the founder did not ask.

The alternative is worse. Today the feedback on a lab's plan comes from inside the lab, or from nobody.

## What it decided

This is the closing record, in full, as the model wrote it and all eight copies confirmed it. A few terms first, because it was written for someone inside the project:

- **The 53** are the validators on Post Fiat's older test network. **The migration** is moving them onto the new chain, which the Foundation alone runs today.
- **TVL** is total value locked: money deposited in the protocol. The **$420k** is my own.
- **The RED section** is the part of my brief that said public trading content had failed.
- **The fee change** is a pending upgrade that assumes one block per second. The chain has no clock yet.
- **The correlated-group cap** is a rule that no more than two starting validators may share an owner or a hosting provider.

> **Session closed.** Here's the record, plain English.
>
> **Core to-dos this week**
>
> *Build (engineering):*
>
> 1. **The identity tool.** Each of your 53 old-chain validators needs to prove they're the same person on the new chain — a signed note from their old key and their new key. No tool makes that note today. Nothing downstream can start without it.
> 2. **The vote collector.** Changing the validator set needs most of them to say yes. You can't collect 53 votes by hand.
> 3. **The sync fix.** A new node still can't download the chain's history to catch up. A willing operator can't start until that works.
>
> *Send (you, hours not days):*
>
> 4. **The message to the 53, by name.** What's ready, what isn't, what you need from them. Nobody has told them any of this. This is the only way they learn they're supposed to move.
> 5. **Fix the payout bug.** Someone's 1000 PFT has been frozen since the 24th. You're about to ask 53 people to trust your payout system.
> 6. **Email auditors for quotes.** Longest wait before the exchange listing, and it's just emails.
>
> *Whenever, doesn't compete:*
>
> 7. **Status notes on the old trade calls**, linked from the originals. Minutes each. Not this week's blocker.
>
> **Drop and delegate:** new chain features, the fee changes, the rest of the pipeline. Real work, doesn't move this.
>
> **Decisions recorded**
>
> - **The validator gate is a migration, not recruiting.** Your 53 existing validators are the outside validators. They have keys and machines. You don't need strangers.
> - **The chain is up. The migration isn't built.** Those are different states and only the second one unlocks anything.
> - **Content is deferred, not dropped.** It isn't the binding constraint this week.
> - **Your $420k counts as TVL.** I was wrong to say otherwise. It gets labeled founder-provided, and external TVL is zero.
> - **The fee change holds** until the block-timing question is settled. Merging a wrong assumption into consensus is expensive to unwind.
>
> **Corrections to the packet before it's pinned** *(the model means the next session's brief; this session's brief was already pinned and is not edited)*
>
> - The RED section is false. The write-ups exist on goodalexander.com. The problem is they aren't linked from the original calls.
> - The $420k is founder capital. It counts as TVL and must be labeled as such wherever it appears.
>
> **Two unknowns that could make this plan wrong**
>
> **One.** The rule caps the starting set at two validators per correlated group. If most of your 53 sit on the same hosting provider, the cap may exclude them no matter how willing they are — and the real problem becomes who qualifies, not tooling. I don't know how they're spread.
>
> **Two.** There's a $20/month credit for old-chain validators. I don't know if it's actually switched on. If it's dark, the 53 have no money reason to follow you across, and the migration stalls for a reason no code fixes.
>
> **Falsifier, on the record:** if the correlated-group cap knocks out most of the 53, this week's build is aimed at the wrong target and this decision was wrong.

Four moments from the session show what a record like this gives a reader. They are picked by me. All thirteen exchanges are public, so the picking can be checked too.

**The model told me no.** I asked whether I should stop work on the chain entirely and write content instead. Its answer began "No — not entirely," and it listed the chain work that only I could do.

**The model caught my brief contradicting me.** I said in chat that I had already written follow-ups to my old trade calls. It replied: "that contradicts the brief I'm working from." My brief said those write-ups did not exist. They did; they were just not linked. The closing record says the brief was false, in those words.

**The model gave ground to me, and you can read exactly how.** It had said my own $420k "must never appear as TVL in any external document." I objected: "why would founder capital not be TVL. it is literally TVL." It withdrew the line, and it attached a condition: call it TVL, label it founder-provided, and report outside TVL as zero. That reversal moved in my favor, and a skeptical holder should look hardest at exactly that kind of moment. On a closed call you would never know it happened. Here you can read my objection, read the concession, and decide whether it was earned.

**The record ends by naming how it could be wrong**: one condition, checkable this week, that would show the work was aimed at the wrong target. Few organizations publish that about their own plan.

## Why a dialogue

The format is old. Socrates wrote nothing. What survives are Plato's dialogues: a claim, an objection, a revised claim, another objection. People have been replaying those arguments for twenty-four centuries, and a reader today can still stop at any line and say "that step does not follow."

That is what a dialectic is: reasoning carried out as an exchange, where each step is exposed to the other party. Three later ideas explain why the exchange is worth keeping.

- **A position improves by meeting its contradiction.** This is the core of Hegel's dialectic. The session has a small case. My brief said the follow-up posts did not exist. I said in chat that they did. What came out was more exact than either: they exist, nobody can find them, and the fix is a link, not a week of writing.
- **A serious claim names what would refute it.** This is Karl Popper's test. The closing record does this in one sentence, and the condition it names can be checked.
- **A decision is legitimate when its reasons were given in public and could be challenged.** This is Jürgen Habermas's argument about public reason.

A lab's planning meeting meets none of these tests from the outside, because the outside cannot see it. The first session meets the first two. The third asks for more: the people affected must be able to take part. That is the next phase, described below. Putting a pinned model on the other side adds one more property: the second party is the same for everyone. Any holder can take the brief, ask the same question, and get the same answer. Any holder can also ask a different question and publish what comes back.

## An alternative to voting and to decree

Post Fiat exists to ask what a society run with AI would look like. Our answer so far: informed dialogues between people and models, kept on a record that can be replayed. This is not a claim that the method is right. It is a claim that it is a third option.

- **A democracy** counts preferences. It records who voted and for what. It does not record why, and it does not require anyone to answer an objection.
- **A decree** is how most protocols are run in practice. The organization at the center decides, and announces.
- **A replayable dialectic** records the reasoning itself and lets anyone test it.

Governments have started putting models into their decisions. Albania appointed an AI system, [Diella](https://time.com/7324934/albania-ai-minister-diella/), to its cabinet in September 2025 to oversee public procurement. The United Arab Emirates set up a [Regulatory Intelligence Office](https://en.aletihad.ae/news/uae/4569345/uae-to-become-first-country-to-utilise-ai-in-writing-laws) in April 2025 to use AI in drafting and amending law. The United Kingdom's ["Humphrey" tools](https://www.resultsense.com/news/2025-10-16-uk-government-ai-tool-saves-75000-days-annual-consultation-analysis/) sorted more than fifty thousand public consultation responses in about two hours. Sweden's prime minister [said he asks a chatbot](https://www.techpolicy.press/when-politicians-mistake-ai-hype-for-strategy/) for second opinions. Taiwan's [vTaiwan](https://www.peoplepowered.org/news-content/digital-participation-case-study-taiwan) process uses language models to summarize citizen deliberation.

These share a gap. In none of them can the public take what the model was told, run it again, and get the same answer. The model is in the room, and the room is still closed. The step Post Fiat takes is to publish all of it: the brief, every prompt, the exact model, every answer, and a proof that two separate machines reproduced it.

## Yes, it can be steered

A brief can be slanted. A question can be leading. A founder can ask until he gets the answer he wants. And a model answering one founder's questions about that founder's own brief could simply hand his view back to him with a neutral face on it.

That is the strongest objection to this design, so here is what stands against it today.

- **The steering is on the page.** The brief is pinned before the session. Every prompt is published in full. If I leave out a fact, anyone can see it is missing. If I lead the question, anyone can read the question.
- **Anyone can run the other side.** Take my brief, fix what you think is slanted, ask the same questions, and publish the difference. The model and its settings are fixed, so the only thing that changed is what you changed.
- **The model did not just agree.** In the first session it refused one of my proposals, contradicted my brief, and attached a condition to the one point it conceded.

Manipulation in a closed room is invisible. Manipulation on a replayable record is evidence.

This does not yet limit a determined founder. It exposes him. The limits come from what is built on the record next: independent parties who score a brief for what it omits, competing briefs on the same question, and validators who replay sessions as routine. Each of those needs the record to exist first.

## "An LLM is not better than a human"

This is the objection every version of this idea gets, so here is the answer.

It is correct, and it is beside the point. Nothing here claims the model is wiser than a person. The claim is that a transparent, replayable dialogue is better for stakeholders than what they have now. What they have now is an announcement after the fact, and no way to test the reasoning behind it.

There is a serious version of the objection: a model's output has not earned the standing of a decision. That is right, and the design does not give it that standing. The standing comes from two older things: reasons given in public, and a named person who answers for the outcome. The model's job is narrower. It is a fixed second party that anyone can question in exactly the same way.

The weaker version compares the new thing to perfection instead of to the alternative. Philosophers call this the nirvana fallacy, or the perfect-solution fallacy. Everyone knows the everyday form of it: "I can't keep to my whole diet, so I may as well have pizza and Coca-Cola every night." Falling short of the ideal is not a reason to choose the worst option on the menu.

Governance by replayable dialogue is a progression. The first session had one human, one model and one brief. It still produced what the organizations in the table above do not publish: its reasoning, its reversals, and the condition under which it would be wrong.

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

Task Node already routes work. Each Hive board keeps a list of what is wanted. Network task routing matches items to contributors, who submit evidence that is verified before any reward is paid. A governance record is the natural source of that list. "The identity tool" is item one in the record above. It is also a task somebody can pick up, with a clear test for done: a validator can sign one note with both keys.

The loop closes at the next session, which opens by stating what was done about the last one. Either the work happened or it did not, and that too goes on the record.

Group participation is the next phase. The first session was a dialogue between one founder and one model, with the public chat included as context. Next, validators and contributors take part directly: their objections enter the packet as their own signed messages, and the model has to answer them.

## Scope

- Only the founder can ask questions today.
- The founder writes the brief. It is pinned and public, and it is still one person's account.
- One model was used. A replay needs the same model revision, the same settings and the same class of GPU. On other hardware the output can differ.
- The check proves the record is what the model produced. It does not prove the brief was fair or the reasoning sound.
- Proofs are pinned to IPFS. Anchoring each one on the Post Fiat chain comes next.
- Turning decisions into routed tasks is done by hand today.

## The short version

Votes are public. Reasons are not. Post Fiat's first governance session put the reasons on a record: a list of work, a set of decisions, corrections to its own brief, and a statement of how it could be wrong. Four machines from four owners produced the same words. Whether the reasoning is good is now a question anyone can answer, because anyone can read it.

That is the first step toward a replayable lab.
