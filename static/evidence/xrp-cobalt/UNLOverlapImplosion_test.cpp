// Standalone experiments for XRPLF/rippled 3.1.3. See README.md for the pin.
#include <test/csf/Sim.h>

#include <algorithm>
#include <chrono>
#include <iostream>
#include <limits>
#include <set>
#include <stdexcept>

namespace {
using namespace ripple::test::csf;
using namespace std::chrono_literals;

void require(bool condition, char const* message)
{
    if (!condition)
        throw std::runtime_error(message);
}

// Follow Consensus_test::testFork, with 20 peers and May's zero link delay.
void overlapSweep()
{
    std::cout << "overlap_pct A B shared synced branches closed_ids validated_ids validated_at_2\n";
    for (unsigned shared = 20;; shared -= 2)
    {
        Sim sim;
        auto const exclusive = (20 - shared) / 2;
        auto left = sim.createGroup(exclusive);
        auto right = sim.createGroup(exclusive);
        auto common = sim.createGroup(shared);
        auto a = left + common;
        auto b = right + common;
        auto all = a + b;
        a.trustAndConnect(a, 0ms);
        b.trustAndConnect(b, 0ms);
        require(all.size() == 20, "wrong union");
        sim.run(1);
        require(sim.synchronized(), "warm-up did not synchronize");
        for (auto* p : all)
        {
            p->openTxs.insert(Tx{static_cast<unsigned>(p->id)});
            for (auto* q : sim.trustGraph.trustedPeers(p))
                p->openTxs.insert(Tx{static_cast<unsigned>(q->id)});
        }
        sim.run(1);
        std::set<Ledger::ID> closed, validated;
        unsigned atTwo = 0;
        for (auto* p : all)
        {
            closed.insert(p->lastClosedLedger.id());
            validated.insert(p->fullyValidatedLedger.id());
            atTwo += p->fullyValidatedLedger.seq() == Ledger::Seq{2};
        }
        std::cout << 5 * shared << ' ' << a.size() << ' ' << b.size() << ' '
                  << shared << ' ' << (sim.synchronized() ? "yes" : "no")
                  << ' ' << sim.branches() << ' ' << closed.size() << ' '
                  << validated.size() << ' ' << atTwo << '\n';
        if (shared == 0)
            break;
    }
}

unsigned number(Peer const* p)
{
    // PeerGroup is pointer-sorted. Use the CSF ID for the paper's numbering.
    return 1 + static_cast<unsigned>(p->id);
}

struct Range
{
    unsigned lo = std::numeric_limits<unsigned>::max();
    unsigned hi = 0;
    void add(unsigned n)
    {
        lo = std::min(lo, n);
        hi = std::max(hi, n);
    }
    friend std::ostream& operator<<(std::ostream& os, Range r)
    {
        return os << r.lo << '-' << r.hi;
    }
};

void example9(bool loss, bool sampleCurrent)
{
    Sim sim;
    auto all = sim.createGroup(102);
    PeerGroup hubs, isolated;
    for (auto* p : all)
    {
        if (number(p) == 51 || number(p) == 52)
            hubs = hubs + PeerGroup(p);
        if (number(p) == 2 || number(p) == 3)
            isolated = isolated + PeerGroup(p);
        for (auto* q : all)
            if (number(q) != (number(p) <= 51 ? 102 : 1))
                p->trust(*q);
    }
    // Two relays, one from each side, with direct links to every peer.
    // In particular P51 trusts P1 and P52 trusts P102.
    hubs.connect(all, 0ms);
    auto const parent = sim.oracle.accept(all[0]->lastClosedLedger, Tx{1});
    auto const x = sim.oracle.accept(parent, Tx{2});
    auto const y = sim.oracle.accept(parent, Tx{3});
    for (auto* p : all)
    {
        for (auto const& l : {parent, x, y})
            p->ledgers.emplace(l.id(), l);
        p->fullyValidatedLedger = parent;
        p->lastClosedLedger = number(p) <= 51 ? x : y;
        require(p->validations.canValidateSeq(x.seq()), "seed sequence rejected");
    }
    // Supply one full validation per signer to every trusting recipient,
    // including itself. Neither sibling has a quorum.
    for (auto* q : all)
    {
        auto const& l = q->lastClosedLedger;
        Validation v{l.id(), l.seq(), q->now(), q->now(), q->key, q->id, true};
        for (auto* p : all)
            if (p->trusts(*q))
                require(p->addTrustedValidation(v), "seed validation rejected");
    }
    for (auto* p : all)
    {
        auto& v = p->validations;
        require(p->quorum == 81 && v.currentTrusted().size() == 101 &&
                v.numTrustedForLedger(p->lastClosedLedger.id()) == 51 &&
                v.numTrustedForLedger(number(p) <= 51 ? y.id() : x.id()) == 50 &&
                v.getPreferred(p->lastClosedLedger, parent.seq()) == p->lastClosedLedger.id(),
                "incorrect initial split");
    }

    std::cout << "\nExample 9 " << (loss ? "P2,P3 links down [0,210s]" : "no loss")
              << "\ns X Y other closed_seq validated_seq current_full synced branches\n";
    if (loss)
        isolated.disconnect(hubs);
    // Start exactly once. Repeated Sim::run(duration) would restart the peers.
    for (auto* p : all)
        p->start();
    unsigned previousX = 51, previousY = 51;
    bool advanced = false, synced = false;
    for (int t = 0; t <= 420; ++t)
    {
        sim.scheduler.step_for(t == 0 ? 0s : 1s);
        unsigned nx = 0, ny = 0;
        Range closed, validated, current;
        for (auto* p : all)
        {
            auto const& l = p->lastClosedLedger;
            nx += l[x.seq()] == x.id();
            ny += l[y.seq()] == y.id();
            closed.add(static_cast<unsigned>(l.seq()));
            validated.add(static_cast<unsigned>(p->fullyValidatedLedger.seq()));
        }
        bool const nowSynced = sim.synchronized();
        bool const nowAdvanced = validated.hi > 1;
        if (nx != previousX || ny != previousY || nowSynced != synced ||
            nowAdvanced != advanced || t == 0 || t == 60 || t == 179 ||
            t == 180 || t == 181 || t == 210 || t == 240 || t == 300 || t == 420)
        {
            std::cout << t << ' ' << nx << ' ' << ny << ' ' << all.size() - nx - ny
                      << ' ' << closed << ' ' << validated << ' ';
            // currentTrusted() can prune stale entries. The passive control
            // skips this call so the other columns can be compared directly.
            if (sampleCurrent)
            {
                for (auto* p : all)
                    current.add(p->validations.currentTrusted().size());
                std::cout << current;
            }
            else
                std::cout << '-';
            std::cout << ' ' << (nowSynced ? "yes" : "no") << ' ' << sim.branches() << '\n';
        }
        previousX = nx;
        previousY = ny;
        synced = nowSynced;
        advanced = nowAdvanced;
        if (loss && t == 210)
            isolated.connect(hubs, 0ms);
    }
}
} // namespace
