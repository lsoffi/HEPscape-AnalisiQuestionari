# Confronto kit, tutti gli eventi

Fonte unica: [workbook principale](../../../data/questionari.xlsx). 917 schede: Roma 271 (Avezzano 158 e Potenza 113), Perugia 46 (Terni), Bari 98, Pisa 502 (Pisa 23 e Lucca 479).

Ogni scheda ha lo stesso peso. Le percentuali sono sui validi della domanda nel kit. 999 indica soltanto risposte vuote; tutte le correzioni Lucca sono confermate e tre schede sono escluse integralmente. La pagina 2 riporta kit, città, evento e numerosità.

Il PDF contiene tutte le domande chiuse e gli approfondimenti del confronto precedente, più il word wall a quattro colori. I colori mantengono l'identità del kit. Il word wall usa conteggi grezzi; le barre delle parole usano percentuali sulle Q2 valide.

Il confronto è descrittivo: pubblico ed eventi differiscono, e non si isola un effetto causale del kit. Per Pisa, 479 delle 502 schede provengono da Lucca.

Rigenerare dalla radice del repository:

```sh
PYTHONPATH=. python scripts/confronta_kit.py data/questionari.xlsx --kits Roma Perugia Bari Pisa --event 'Tutti gli eventi' --out reports/confronto-kit/tutti-gli-eventi
```
