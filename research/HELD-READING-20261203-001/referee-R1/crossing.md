# A whole crossing under the registered gate

At height three, take the first nine distinctions of each group of the P6 tower. Their three iterated majorities form the layer-two crossing indexed by $(0,3,6)$. The original 216 tower laws are present before any outside birth. A construction with 184 births holds all three positive readings. A second construction with 508 births also lets every allowed state of the original tower extend.

### How to hold one positive reading

For each group use a separate output $o$ and fresh pairs $(u_i,v_i)$. Associate four input distinctions to each pair. Their positions use two out of three blocks and two out of three members in each chosen block. If all four equal $o$, the group's iterated majority equals $o$. Put a knot on $(u_i,v_i,o)$ and one on $(u_i,v_i,c)$ for each of its four inputs $c$.

It remains to ensure that some pair agrees. For the compact construction use nine choices, indexed by two ternary digits. At each digit choose the index digit or its successor modulo three. Use the following two lists of indices.

- $(0,1,4,5,6,0)$. For consecutive entries $i,j$, put a knot on $o,u_i,u_j$, then one on $o,v_i,v_j$, alternating.
- $(0,2,3,7,8,0)$. Do the same, starting with the $v$'s.

If every pair were unequal, label it by which member equals $o$. The first list rules out the label $u$ at index zero. Starting with that label forces the next label to be $v$, then $u$, until the last knot forbids the starting label. The second list rules out $v$ there by the same argument. Thus some pair agrees. Its two members must equal the opposite of $o$, so its four inputs equal $o$. The positive reading is held without holding any intermediate block reading.

For the version retaining every input, use all 27 ways to choose the four inputs. Take the two lists $(0,1,\ldots,12,0)$ and $(0,13,14,\ldots,26,0)$, with the same alternation. Each list still contains an odd number of steps. All 512 assignments to a group's nine inputs extend with the correct reading, checked separately for each group.

### How the three parts meet the tower

Put a knot on the three outputs. For every original pair $(A[p],B[p])$ whose allowed C words meet the chosen nine C distinctions, put a knot on the pair and the C output. There are 18 such pairs at height three. Equal members of such a pair force four of these nine C distinctions to their opposite value in a pattern that fixes the iterated majority. The corresponding knot therefore holds in every original tower state with its calculated C reading. The three original readings already obey their crossing knot. These are all the additional requirements on shared distinctions. In the 508-birth construction the three private extensions can consequently be chosen independently for every original state.

| Beside P6 | Outside births | Prefixes admitted | Tower laws needed at its own top | Original states |
| --- | ---: | ---: | ---: | --- |
| Height two, top crossing | 175 | 175 | 0/36 | Restricted |
| Height three, layer-two crossing | 184 | 184 | 144/216 | Restricted |
| Height three, same crossing | 508 | 508 | 144/216 | All extend |

The compact construction excludes the previously allowed word `110 011 000` on the chosen A distinctions. All three constructions allow exactly six words at the selected crossing and at the whole tower's top. The joining knot is implied by the others. Deleting all original tower laws also leaves the selected crossing bound, because its three private parts and their joining knot suffice. Single-law strictness at the tower's own top is a separate test from retaining its allowed states.

### Verification

The replay adds the original pair-to-output knots, then the output triple, then the private pair-to-output knots, and then the remaining knots in the order in the code. Every birth shares a distinction with the preceding stage. New distinctions can be numbered at their first occurrence. Two exact projection checks agree on each final gate. A final-state witness for a permitted word also witnesses it at every prefix on which its distinctions are held. Only equal words on future stated knots need further checks. A witness after deleting just that knot suffices, or the replay queries the prefix directly. Separate majority circuits test the three outputs for disagreement, the crossing words and the tower-law deletions. [Replay](crossing_check.py) · [Results](crossing_counts.json)
