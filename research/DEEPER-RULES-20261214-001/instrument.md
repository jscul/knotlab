# Design

No predictions were frozen; this is an exploratory construction, and the order of work is recorded here.

**Gadgets** (`code/gadgets.py`). A gadget is a six *X* with two contributions issued inside it, by *X*'s first two
pairs, each grown one of two ways (THREE-INPUTS' A and B, names matched), joined to each other twice, both join sixes
narrowed by four births inside them. *X*'s kept names then read "either of its two contributions allows both parities"
(the referee's parity proof in THREE-INPUTS R2). With two gadgets this is THREE-INPUTS' "four as two pairs" tape (16
histories); with three, 64 histories. A four-gadget base was tried and failed (a join or narrowing became illegal in some
history); it is reported, not used.

**Gates** (`code/levels.py`). A gate is a pair of names. Paying it means: in each history, pay the gate where it is
legal and a fixed rival where it is not; both births issue the same six names, so the histories keep matched names and
counts while differing in which pair was paid. A gate's value in a history is whether it was legal there. After the
gates are paid, every pair of live names outside the contributions is read as a function of the gates' values, and the
least set of gates it is a function of is recorded (each gate in the set must matter).

**Order of work.** (1) On the two-gadget base, the level-one gates (7, 13) and (19, 21), which read "either of the first
two contributions" and "either of the second two", were paid with rivals (22, 23) and (24, 25); level-two pairs were
read. (2) On the three-gadget base the same, then a level-two gate and a level-three gate were chosen by hand from the
reading and paid, and the next level read. (3) An automatic rule (`code/auto.py`) then built further levels with no
hand choice after level one: candidates are the pairs that are a function of the newest gate and exactly one other gate,
both mattering; one is picked at random (seeded); its rival is a random pair of two unpaid names of one six issued by an
earlier gate payment (or of the untouched six), legal in every history. A second rival rule (any pair legal in every
history) was run as a scaffold comparison after the first had worked.

**Engines.** The referee's KEPT-CHANGES engine (`code/ref_engine.py`, no size limit) for the searches; `code/law3.py`
with its block limit raised as the second engine where it can run.

Scaffolds: the gadgets, the paying rule (the gate where legal, a rival elsewhere), the rivals, the choice of each next
gate (by hand at levels two to four on the hand run; the automatic rule after), and the seeds.
