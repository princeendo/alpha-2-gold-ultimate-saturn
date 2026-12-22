# Check an e6_trace.sh log round by round; exit 1 unless the match was won (main
# state 1.2.4, the map before the next opponent; a loss goes to 1.3 instead) and
# every round that ended with P1's life full logged a write to P1's +0xE6 by
# 0x0607B818, the counter's write for a win on time.
/^round / { round++; writes = 0 }
/^data .* PC=0607B818 / { writes++ }
/^state .*'main': \(1, 2, 2, 3\).*'life': \(144,/ { perfect++; if (!writes) missed++ }
/^state .*'main': \(1, 2, 4,/ { won = 1 }
END {
    print round + 0, "rounds,", perfect + 0, "perfect,", missed + 0, "of them without a +0xE6 write"
    if (!won) print "fight not won"
    exit !won || missed
}
