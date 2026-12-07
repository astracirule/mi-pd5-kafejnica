-- v3.sql: trīs visvairāk pārdotie ēdieni
SELECT e.nosaukums,                        -- ēdiena nosaukums
       SUM(r.daudzums) AS pardots          -- cik gabalu pārdots visos pasūtījumos kopā
FROM pasutijuma_rindas AS r                -- ņemam visas pasūtījumu rindas
JOIN edieni AS e                           -- savienojam ar ēdienu tabulu, lai iegūtu nosaukumu
  ON e.id = r.ediena_id                    -- rinda atbilst ēdienam, ja numuri sakrīt
GROUP BY e.id, e.nosaukums                 -- sagrupējam pa ēdieniem
ORDER BY pardots DESC, e.nosaukums         -- vispirms visvairāk pārdotie, vienādiem – pēc nosaukuma
LIMIT 3;                                   -- tikai pirmie trīs
