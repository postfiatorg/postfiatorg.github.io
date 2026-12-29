#include <test/csf/impl/Sim.cpp>
#include <test/csf/impl/ledgers.cpp>
#include <xrpld/consensus/Consensus.cpp>
#include <libxrpl/beast/utility/beast_Journal.cpp>
#include <libxrpl/json/json_value.cpp>
#include <libxrpl/json/json_valueiterator.cpp>
#include <libxrpl/json/json_writer.cpp>
#include <libxrpl/basics/Log.cpp>
#include <libxrpl/basics/contract.cpp>
#include "UNLOverlapImplosion_test.cpp"

#include <string_view>

int main(int argc, char** argv)
{
    if (argc > 2 || (argc == 2 && std::string_view(argv[1]) != "--passive"))
    {
        std::cerr << "usage: overlap [--passive]\n";
        return 2;
    }
    overlapSweep();
    example9(false, argc == 1);
    example9(true, argc == 1);
}
