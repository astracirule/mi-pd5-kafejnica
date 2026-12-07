-- v2.sql: katra pasūtījuma kopsumma
SELECT p.id,                                          -- pasūtījuma numurs
       p.klients,                                     -- klienta vārds
       SUM(r.daudzums * r.cena_centi) AS kopsumma_centi  -- saskaita (daudzums × cena) visām rindām
FROM pasutijumi AS p                                  -- ņemam pasūtījumu tabulu
JOIN pasutijuma_rindas AS r                           -- savienojam ar pasūtījuma rindām
  ON r.pasutijuma_id = p.id                           -- rinda pieder pasūtījumam, ja numuri sakrīt
GROUP BY p.id, p.klients                              -- sagrupējam rindas pa pasūtījumiem: viena rezultāta rinda katram pasūtījumam
ORDER BY p.id;                                        -- kārtojam pēc pasūtījuma numura
