---
title: "Two Kinds of Proof of Authority: XRP and Cobalt"
date: 2026-12-29T00:00:00Z
draft: false
summary: "Both rely on a list of known validators. They differ in who can change that list, and in what happens while people disagree about it. The core claims about both protocols link to machine-checked proofs."
author: "Post Fiat"
categories:
  - Post Fiat Research
tags:
  - Post Fiat
  - Research
  - L1
  - Cobalt
  - XRPL
  - Consensus
  - Governance
  - Lean 4
---

In a proof-of-authority network, known validators sign the ledger. There is no mining, and no stake decides who has a say. A validator has authority because it is on a list. XRP's community does not usually use the term, but its trusted lists fit that description, and so do ours.

So the hard question is not how the validators sign. It is **who can change the list, and what happens while people disagree about it.**

- **On the XRP Ledger** each server brings its own list. The protocol does not check whether the lists fit together, and it works safely as long as they are nearly the same. In practice most servers download theirs from the same publishers.
- **With Cobalt** the validators change the list together, inside the protocol, and they may trust different people while they do it.

Cobalt comes from the same place as XRP. Ripple's own research group published it in 2018 and described XRP's protocol as [safe "in the interim while transitioning to Cobalt"](https://arxiv.org/abs/1802.07242). That transition never happened.

**One layer or two.** XRP does two jobs with one mechanism: the lists that confirm every ledger are also where trust is decided. The [Cobalt paper](https://arxiv.org/abs/1802.07240) separates the jobs. A fast committee, the same for everybody, confirms the payments. Cobalt, which "performs relatively slowly" on single transactions, decides who sits on that committee and which rules it follows.

Post Fiat follows this layout. So for payments we do use one common list. The difference is that nobody publishes it. The validators decide on it, and the ledger records it. In a committee of six, five must sign and one may be faulty. A committee in which more than that fail cannot be repaired by Cobalt in our design. The paper's appendix describes a way, which we have left out for now.

We link the core claims to proofs that a computer has checked, and say what those proofs cover.

## The short version

| | XRP Ledger | Cobalt, as Post Fiat will use it |
|---|---|---|
| Where the list comes from | Each server's own settings, usually from two publishers | The committee: the ledger, by a vote of the validators. Whom each validator trusts: its own settings |
| What disagreement about trust can affect | The confirmation of every ledger | Changes of validators and rules. If they stall too long, blocks wait |
| How much two people's trust must overlap | About 90% of the list in the worst case | One group in common. With XRP's numbers that means a little over 60% |
| An even split, with nobody lying | Can stay stuck until people step in | There is always a way forward to one result, if the validators are linked and enough of them work and are honest |
| Validators that go offline | The Negative UNL adjusts, slowly and within limits | A fixed number may be missing. Beyond that, operators must act |
| Track record | Live for more than a decade | New. Post Fiat is building it |

## How XRP does it

Each server has a Unique Node List, or UNL: the validators it trusts not to collude. Normally a ledger is final for that server when at least 80% of its list has signed it.

This is safe only if the lists overlap enough. XRP's documentation says it plainly: 60% was once thought to be enough, but in the worst case [90% is needed to prevent a fork](https://xrpl.org/docs/concepts/consensus-protocol/unl). So the network relies on recommended lists. By default a server uses two, one published by the XRP Ledger Foundation and one by Ripple.

In practice that works. Servers that use the same lists overlap completely. The price is that a different choice is risky, and the documentation [advises against it](https://xrpl.org/docs/concepts/consensus-protocol/consensus-protections). Anybody may choose. Hardly anybody safely can. That gives the publishers of the lists a weight that the protocol itself does not mention.

## How Cobalt does it

In Cobalt each validator names one or more groups that it trusts, and in our design it publishes them under its own signature. Every group comes with two numbers: how many members must take part, and how many may lie. With six members the numbers are five and one.

Two honest validators that share **one** sound group, with the same two numbers and no more liars than it allows, never decide differently. *Sound* means that any two sets of members large enough to decide have an honest member in common, and that liars can never be half of such a set. The rest of their lists may differ. Different pairs may even share different groups. For the network as a whole to keep moving, every two healthy validators in it need such a group in common, so people still have to coordinate. But they coordinate on having something in common, not on having the same list.

A change goes through three stages. Take a group of six in which five must take part.

1. **Support.** Somebody proposes a change. Each validator whose operator agrees says so. When a validator has heard that from five, it says "ready". When it has heard "ready" from five, it accepts the proposal. "Ready" is a report about others, not an opinion. A validator that hears it from only two may join in, because at least one of the two is honest.
2. **Time.** The validators give the proposal an official time together, so that whoever proposed it cannot choose the moment.
3. **Choice.** If only one proposal is open, it wins. If two are open, some validators vote for A and some for B, and neither gets five. Then nobody has to give in. All keep both proposals in the race and draw a shared random number, which nobody could know before the vote. It ranks A and B the same way for everybody, and in the next round all vote for the same one.

The random number is what sets this apart. XRP breaks an exact tie with a fixed rule, by comparing the hashes of the two ledgers. That works when everybody counts the same votes. When lists differ, each half can see itself ahead, and then a fixed rule leaves both where they are. In Cobalt nobody has to be ahead. The random number settles it, usually within a few rounds. It has to be unknown until the vote, because an attacker who knew it could arrange the messages so that the tie goes on.

No single party makes it. Several keys from different validators go into every number. Each key is also shared out among the members of a group, so that it still works when its maker is gone, and so that as many members as may lie cannot use it. As long as one key is safe, nobody can predict the number. If all were broken, for example by a quantum computer, decisions could be delayed but not made wrong.

Messages may take any time to arrive. A Cobalt validator that has not heard enough simply waits. It never decides because a clock ran out, so a slow network delays a decision but cannot make two validators decide differently.

## How much has to be shared

The Cobalt paper also asks how its rule compares with XRP's if we keep XRP's numbers: a list of 100, 80 votes, and at most 20 liars. Its answer is that a little over 60% in common is enough. The reason fits into a few lines.

Take two lists of 100 names that share 61. A decision needs 80 votes, and at most 20 validators lie.

- You need 80 votes for A. At most 39 come from names only you have, so at least 41 come from shared names.
- I need 80 votes for B. In the same way, at least 41 come from shared names.
- That makes 82 votes from 61 validators, so at least 21 voted for both.

Only liars do that, and there are at most 20. We cannot reach different decisions. With 60 shared names the sum would just fail.

Why does this not work for XRP as well? Because an XRP validator may leave the ledger it was working on for one with more support. One round of votes does not hold it in place. The [analysis of the protocol](https://arxiv.org/abs/1802.07242) therefore asks for more: once one server has finalized a ledger, more than half of every other list must be honest validators that signed it too. That pushes the requirement to roughly 90%. It is a sufficient condition, and the authors leave open whether a finer one exists.

## The case with 102 validators

The same paper contains an example that shows the difference better than any percentage.

There are 102 validators. The first 51 trust numbers 1 to 101. The other 51 trust numbers 2 to 102. The lists agree on 99% of their names. Nobody lies, and nobody is offline.

Now let the first half sign ledger L and the second half ledger L′. Each validator sees 51 signatures for its own side and 50 for the other. XRP's rule never moves a validator to a side that is behind, and here each validator sees its own side one vote ahead. So nobody moves. Neither side has the 81 signatures it needs. The network waits until people step in.

![The 102 validators: with XRP's rule each side sees 51 against 50 and stays. With Cobalt a shared random number ranks both proposals the same way for all.](/blog/xrp-cobalt-split.svg)

Cobalt gets through with the same people and the same lists. In our model each validator has two groups: its whole list of 101, exactly as in the XRP example, and the 100 names that all of them share. It needs enough members of both before it decides: 68 of its 101 and 67 of the shared 100. The shared group keeps any two validators from deciding differently, and the random number breaks the tie.

One objection is fair. The shared group does the work here, and XRP would not be stuck either if all 102 used exactly those 100 names. The difference is what people must give up. In XRP they would have to drop the names on which they differ. In Cobalt they keep them, and those names still count, because a validator waits for enough members of both groups.

The shared group does not appear by itself. Somebody has to suggest it, and well-known lists will probably play a part here too. What the protocol adds is that the arrangement is visible. Before an operator changes groups, our specification asks the program to show which other validators would still share a group with it, and how many liars each of those groups can bear.

**What a second group buys.** Suppose a bank will only follow the network if its own five auditors take part. In XRP it would add them to its list, and every added name takes it further from everybody else, towards the point where the two can part ways. In Cobalt it names the auditors as a group of their own, beside the group it shares with the rest. Its validator now waits for both. It cannot decide differently from the others, because the shared group is still there. If its auditors fall silent, the bank waits.

## Trying it in XRP's own simulator

The 102 validators show how a network can stop. Too little overlap has another result: it splits.

XRP's software ships with a simulator of its own consensus. We [first used it in May](https://agti.net/intelligence-reports/2026/05/26/xrpl-rippled-open-p0-freeze-audit/) and have now published [a small program that anybody can run](https://github.com/postfiatorg/postfiatorg.github.io/tree/main/static/evidence/xrp-cobalt). We divided 20 validators into two groups and let their lists share less and less. At 20% overlap all of them still ended on one ledger. At 10% two different ledgers were final. Nobody lied and no message was late. Neither side saw an error, because the software counts signatures from its own list and never compares that list with others. The 90% in XRP's documentation is the margin for the worst case, with liars and delays.

We also gave the simulator the 102 validators, already split into halves. With every message delivered, they stayed split for the whole run of seven simulated minutes, and no new ledger became final. When we cut two chosen validators off for three and a half minutes, their old signatures expired, the balance tipped, and the network came back together. So a lucky disturbance can free it. The rule itself does not.

XRP's design prefers to stop rather than split, and stopping is not only theory. On 4 February 2025 the XRP Ledger [stood still for about an hour](https://bitcoinist.com/xrp-ledger-halted-1-hour-ripple-cto-responds/). No funds were lost. According to a first assessment by Ripple's David Schwartz, validators kept working but their signatures were not being published. At least one operator stepped in by hand, and he left open whether that ended it or the network recovered by itself. That was a different fault from the split above. It shows why it matters what a network does when agreement fails.

On an ordinary day neither network meets these cases. XRP runs with nearly identical lists, and our payments run with one. They matter when trust really differs: when a list is being changed, when two publishers drift apart, or when operators choose for themselves.

## The proofs

[Lean](https://lean-lang.org/) is a program that checks mathematical proofs step by step. If a step is missing, it refuses. Each line below links to the exact statement in our public repository.

| Claim | Proof |
|---|---|
| **XRP can get stuck.** In the paper's model, the 102 validators can reach a split after which nobody ever changes sides and no new ledger is ever final | [`xrp_can_get_stuck`](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-not-stuck/NotStuck/Xrp.lean#L516) |
| **Cobalt has a way forward.** In a linked network with a working random number, the choice between proposals never gets stuck: from every state it can reach, there is a way on in which every validator gets a result, unless faulty ones cut it off | [`cobalt_not_stuck`](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-not-stuck/NotStuck/Cobalt.lean#L41) |
| **It works for the same 102.** Every validator still listens to exactly the names on its XRP list. From the same split, all 102 can get the same result | [`same_lists`](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-not-stuck/NotStuck/Cobalt.lean#L125), [`split_not_stuck`](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-not-stuck/NotStuck/Cobalt.lean#L262) |
| **No two answers.** Two honest validators that share a sound group, within its limit of liars, never get different results | [`consistency`](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-v2/CobaltV2/Value.lean#L104) |
| **One order.** Under the same condition they put all changes in the same order | [`one_order`](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-v2/CobaltV2/Slots.lean#L212) |
| **No change without support.** If the healthy validators around you are linked, a majority of the honest members of a group you trust supported it | [`democracy`](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-v2/CobaltV2/Slots.lean#L336) |

Here is the first one, as it stands in the file:

```lean
theorem xrp_can_get_stuck {φ : Ledger → Ledger → Nat} (hφ : ∀ a b, φ a b ≤ 1) :
    ∃ w, Steps unl φ start w ∧ ∀ w', Steps unl φ w w' → ∀ i, i < 102 →
      side [0] [1] i <:+ (w'.node i).work ∧ ∀ m, m ≠ [] → ¬ FullyValidated (unl i) w' m
```

In words: there is a state `w`, reachable from the start, such that in every later state `w'` each of the 102 validators is still on its own side, and no new ledger is fully validated for any of them. (`φ` is XRP's rule for breaking ties.)

To check all of this yourself:

```bash
git clone https://github.com/postfiatorg/postfiatl1v2
cd postfiatl1v2 && git checkout 4585c2a4d
(cd formal/lean/cobalt-not-stuck && lake build)
(cd formal/lean/cobalt-v2 && lake build)
```

Both packages need only Lean itself. No proof is left unfinished, and we added no axioms of our own.

## What the proofs do not say

- **They are about rules, not programs.** They do not show that our code, or XRP's, follows the rules.
- **The XRP model follows the paper.** It keeps the last signature of each validator forever. The real software drops signatures after a few minutes, so a live network that loses messages for minutes can behave differently, as in the simulator run above. The proof shows that the split is possible. It says nothing about how likely it is, and we know of no case in which it has happened.
- **"A way forward" is not a promise of speed.** Lean shows that the way exists. That a result comes with probability 1 is proved in the [Cobalt paper](https://arxiv.org/abs/1802.07240), not by us. It needs messages that arrive and working keys for the random number.
- **The percentages are not in Lean.** The 90% and the 60% come from the two papers. Our proofs start from a shared group, not from a percentage.
- **They are about different layers.** The XRP proof is about confirming ledgers, the Cobalt proofs are about choosing changes. The XRP model also leaves open how a validator builds its first proposal, so the split is reached by free choice.
- **They limit the liars.** If a group has more liars than its number allows, the promise ends.

The notes to the [first](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-not-stuck/README.md) and the [second package](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/formal/lean/cobalt-v2/README.md) list the assumptions in full. Unless they say otherwise, the proofs take the trusted groups as fixed.

## What XRP does better

**It runs.** XRP has confirmed ledgers for more than a decade. Cobalt has a paper, proofs and code in progress. Years of use count for a lot.

**It copes with absence.** Since 2021 XRP has had the [Negative UNL](https://xrpl.org/docs/concepts/consensus-protocol/negative-unl). Validators can agree to leave an unreliable member out of the count for a while. It adds at most one about every 15 minutes, stops at about a quarter of the list, and never lets the requirement fall below 60% of the full list. Cobalt has nothing like it. If too many members of a group go silent, operators have to change their groups by hand.

But the Negative UNL solves another problem. It helps when a minority is offline or out of step with the rest, not when the network is split down the middle. Even the lowest limit, 60% of 101, asks for 61 signatures, and each side has 51.

**Its blocks do not wait for governance.** In our design they can. If an accepted change stays undecided for too long, or too many validators stop reporting, blocks stop, so that no two validators run different rules. The paper asks for this, and it is a real cost.

## What we are building

Post Fiat is building Cobalt as the paper describes it, for a ledger whose validators can govern themselves.

The [specification](https://github.com/postfiatorg/postfiatl1v2/blob/4585c2a4d664b218fe90b877ed0fbc2bce496790/docs/specs/cobalt-v2.md) is public, and its core rules are proved in Lean. The code is [being written in the open](https://github.com/postfiatorg/postfiatl1v2/issues/925), step by step, and every step is read against the specification before it is merged. The broadcast of proposals, the voting, the choice between competing proposals and the ordered record of changes are already on our main branch. The shared random number and the link to the blocks come next.

It starts on our test network. From there it is made for what comes after: independent operators who run validators and choose for themselves whom they trust.

## What to take away

XRP and Cobalt both rest on people deciding whom to trust. Neither removes that.

XRP keeps the decision outside the protocol. That is simple, and it has worked for more than a decade. It also means that nobody can safely stray far from the published lists, and that a lasting change of the list happens outside the protocol.

Cobalt brings the decision inside. A change of validators is proposed, supported, dated and recorded, and two validators that share a sound group cannot end up with different answers. The price is a more complicated protocol, one that has yet to prove itself in use, and blocks that can wait if governance stalls.

We are building the second kind, because a network that wants independent validators needs a way for them to govern it together.
