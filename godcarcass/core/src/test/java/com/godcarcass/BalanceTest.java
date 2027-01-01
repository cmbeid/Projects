package com.godcarcass;

import static org.junit.jupiter.api.Assertions.*;

import java.util.Arrays;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class BalanceTest {
    @Test
    void pacing() {
        BalanceBot[] b = IntStream.range(0, 6).parallel().mapToObj(i -> {
            BalanceBot q = new BalanceBot(100 + i, i % 2 == 0 ? .55 : .3);
            q.play(30, true);
            return q;
        }).toArray(BalanceBot[]::new);
        for (int i = 0; i < 2; i++) System.out.println("bot " + i + "\n" + b[i].log);
        for (int z = 0; z < 6; z++) {
            int zz = z;
            System.out.println(Defs.BOSSES[z].name() + ": " + Arrays.toString(Arrays.stream(b).map(q -> q.bossAt[zz] == 0 ? "-" : BalanceBot.hm(q.bossAt[zz])).toArray()));
        }
        for (BalanceBot q : b) {
            assertTrue(q.bossAt[0] > 8 * 60 && q.bossAt[0] < 70 * 60, "first boss should take 8 to 70 minutes, took " + q.bossAt[0] / 60);
            assertTrue(q.bossAt[2] > 0 && q.bossAt[2] < 6 * 3600, "the first Heartbeat should be reachable within 6 hours");
            assertTrue(q.bossAt[5] == 0 || q.bossAt[5] > 5 * 3600, "the last boss should not fall in an afternoon");
        }
    }
}
