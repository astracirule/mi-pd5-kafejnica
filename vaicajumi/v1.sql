-- v1.sql: visi pieejamie ēdieni (ēdienkarte)
SELECT nosaukums, kategorija, cena_centi   -- rādām nosaukumu, kategoriju un cenu centos
FROM edieni                                -- dati no ēdienu tabulas
WHERE pieejams = 1                         -- tikai tie ēdieni, kurus var pasūtīt
ORDER BY kategorija, cena_centi;           -- vispirms pēc kategorijas, tad pēc cenas augošā secībā
