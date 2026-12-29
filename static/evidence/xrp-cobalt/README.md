# Two trust lists in rippled 3.1.3

Run `./run.sh` on Linux. Allow about a minute and 4 GB of free memory. On Ubuntu 24.04 the build uses `g++`, `curl`, `ca-certificates`, `tar`, `libboost-dev`, `libboost-container-dev`, `libhowardhinnant-date-dev` and `libxxhash-dev`.

The script downloads [XRPLF/rippled at 46b241a](https://github.com/XRPLF/rippled/tree/46b241ace8b30d9c9775d60ffba7d24b21903896), checks the archive SHA-256 and builds one C++20 executable. It includes the upstream simulator (CSF), consensus code and a few supporting files for logging and JSON, all unchanged. It never starts a server or contacts the XRP Ledger network. Only the initial source download needs internet access.

`./run.sh build` and `./run.sh run` separate compilation and execution. The default cache is `.build/`. Set `WORKDIR` to put it elsewhere. To check an existing build against the recorded output, run `./run.sh run | cmp - results.txt`.

## Decreasing overlap

A unique node list (UNL) names the validators whose votes a peer counts. Each row starts with 20 fresh peers. Two equally sized groups trust and connect to everyone in their group, including self-trust. A peer in both groups trusts all 20. The percentage is the number shared divided by **20**, so 10% means two shared peers in two groups of 11.

We follow [Consensus_test::testFork](https://github.com/XRPLF/rippled/blob/46b241ace8b30d9c9775d60ffba7d24b21903896/src/test/consensus/Consensus_test.cpp#L753-L807) with May's population and zero link delay. After one warm-up ledger each peer starts with one transaction per trusted ID. We run one more ledger and read CSF's result. The missing original source leaves the exact setup uncertain.

A peer can close a ledger locally before enough trusted peers validate it. CSF reports synchronization when everyone agrees on both the last closed ledger and the last fully validated ledger. It counts branches only among fully validated ledgers, counting an ancestor and its descendant on the same chain once. The last three columns count distinct closed IDs, distinct fully validated IDs and peers fully validated at sequence 2.

The [full sweep](results.txt) agrees with the surviving May table. Everyone agrees through 20% overlap. At 10% there are two validated branches. Eighteen peers fully validate sequence 2 and two still count the common parent as their last fully validated ledger. There are three different local closes. At zero overlap all 20 fully validate sequence 2 on two separate branches.

## A split with almost identical lists

We start from [Chase and MacBrough, Example 9, page 19](https://arxiv.org/pdf/1802.07242#page=19). P1–P51 trust P1–P101. P52–P102 trust P2–P102. Everyone knows a fully validated parent at sequence 1 and two different children X and Y at sequence 2. The first group has closed and voted for X, the second for Y. We check that everyone sees 51 votes for their own side and 50 for the other. Full validation takes 81. We supply this split directly and do not try to cause it.

All 102 validators run for 420 simulated seconds. P51 and P52 each connect to all peers with zero delay. They relay messages using CSF's ordinary rules. We add no more transactions. The table records how many last closed ledgers descend from or equal X or Y, plus ranges across peers for closed sequence, fully validated sequence and current full votes. It prints selected seconds and changes in branch populations, synchronization or whether any peer has advanced full validation.

* **No loss.** Both groups keep closing ledgers and refreshing their votes. At second 420 they are still split 51–51 at sequence 142. Nobody has fully validated past the common parent. This is why CSF says one validated branch even though the peers disagree.
* **Temporary message loss.** After seeding the same votes we disconnect both links of P2 and P3. They keep running. At second 180 unrefreshed votes age out of the [current set](https://github.com/XRPLF/rippled/blob/46b241ace8b30d9c9775d60ffba7d24b21903896/src/xrpld/consensus/Validations.h#L149-L166). The connected X voters have lost two votes on their own side. At 182, 100 peers are on Y. Full validation advances by 185. We restore the links just after the sample at 210. All 102 agree on Y at sequence 74 by 221.

The loss case is one chosen outage. The experiment does not establish a general recovery rule. To skip reading the current vote counts during execution, use `./run.sh run --passive`. Reading them can clear stale votes. The other columns matched in this control.

These are finite simulations of specific trust lists, links and starting states. They cannot tell us how likely a split is on the live network, establish a safe overlap threshold or prove the split lasts forever.
