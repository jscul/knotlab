# Physical replays from one seed knot

The [replay](examples.py) checks the three short positive routes in the [proof](proof.md). It starts with one eight-name seed, conjoins each physical knot relation and forgets exactly the two paid names. It tests a pair by a two-letter flip of literal missing words. At \(D\) it checks the whole projection and whether the full table is the product with its exterior. At both tests the two watched names must survive, including on the altered history. The displayed prices multiply every actual named pair probability under uniform eligible first name, then uniform legal partner, including all outside draws as competitors.

Pay seed names \(1,2\), issuing \(9,\ldots,14\). Cross \(3,9\), then \(4,10\), then \(5,11\), leaving \(Z=(6,7,8)\) mixed. The three issues from those crosses begin at names \(15,21,27\). Take the first as the target six. To start it at size \(s=4,5,6\), make \(6-s\) additional crosses on its first slots against the corresponding first slots of the second issue. The first remaining target name then pays \(6\) at \(f\). At size four or six the altered \(f\) instead pays \(6,7\); at size five it pays \(27,28\), whose common exterior square is supplied by the third issue's still-mixed four remaining names. The output numbering is identical throughout each pair of replays.

| Target size | Global birth of \(J\) | Watch at \(f\) | Watch at \(J\) | Actual price from just after \(f\) | Rival price from just after its \(f\) |
| --- | ---: | --- | --- | ---: | ---: |
| 4 | 11 | \(20,8\) | \(55,58\) | \(1/3669494400\) | \(1/275952251520\) |
| 5 | 11 | \(20,8\) | \(55,58\) | \(1/1702645401600\) | \(1/260086053427200\) |
| 6 | 14 | \(20,8\) | \(73,76\) | \(1/454107113406032486400000\) | \(1/6322909064599492485120000\) |

Both meetings are offered before their tested payment. In all three actual histories each is refused afterward. The single rival keeps both afterward, with all intervening payments made on the same physical inputs. Each actual \(D\) is the independent set of 30 mixed even words. Each rival \(D\) projects to all 62 mixed words and is attached to its exterior. The script prints the full seed-to-\(J\) prices as well. The earlier-watch conclusion is verified for these examples.

Run \(\texttt{python3 -B examples.py}\) in this directory. With a 512 MiB virtual memory cap, the size-four actual pilot took 0.04 seconds and 18,776 KiB. All six complete named replays took 0.10 seconds and 20,448 KiB under a thirty-second cap. The no-square proof applies without requiring the alternate pair to satisfy this checked extra watch.
