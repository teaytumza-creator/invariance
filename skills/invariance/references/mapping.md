# Structure mapping

Read this when you are about to transfer a mechanism from one domain to another
— from a story to a plan, from physics to an organisation, from a system you know
to a system you do not.

## Relations, not things

The transferable content of an analogy lives in its **relations**, not its
objects.

"Weak analogy: this is like water flowing through pipes."

That sentence maps *pipes* to *something* and *water* to *something*, which
carries no mechanism. The version that carries a mechanism is a statement about
a relation: pressure difference drives flow, and flow is limited by resistance.
Now there is something to look for in the target.

## The procedure

1. **Name both domains.** Source S, target T. Be specific about the boundary of
   each; most bad analogies come from comparing a part of one to the whole of
   another.
2. **Split each into entities, attributes, and relations.** Entities are the
   things. Attributes are properties of individual things. Relations connect
   things, and higher-order relations connect relations.
3. **Propose a one-to-one mapping of entities.** Two distinct source entities
   collapsing into one target entity is usually a sign that the analogy is
   being used to make something disappear.
4. **Map first-order relations.** `drives(x, y)` in S corresponds to
   `drives(f(x), f(y))` in T — same roles, same argument positions.
5. **Map higher-order relations only after their arguments map.** A pattern
   about patterns is the most valuable part of an analogy and the easiest to
   fake.
6. **Record what did not map.** The unmatched entities and relations are where
   the analogy will fail, and they are the part most likely to be omitted from
   the summary.
7. **Derive a prediction.** The mapping should imply something about T that you
   did not already know. If it predicts nothing new, it is decoration.
8. **Test the prediction in T.** If it fails, revise or abandon the mapping.
   Never adjust the observation to protect the analogy.

## The distinction that matters

| Situation | Name | What to do |
| --- | --- | --- |
| Relations map, surface does not | Structural correspondence | Worth testing |
| Surface maps, relations do not | False analogy | Do not reason from it |
| Both map | Ordinary similarity | Not an insight; already known |
| Neither maps | Coincidence | Drop it |

Only the first row is worth the effort. It is also the hardest to reach, because
surface similarity is what pattern-matching produces first and most fluently.

## Where this goes wrong

**Mapping attributes instead of relations.** "Both are fast" is an attribute.
"Both accelerate under load" is a relation. The second is usable; the first is
not.

**Treating isomorphic as a compliment.** Structures are isomorphic only when a
specific structure-preserving correspondence has been established. Using the
word for a loose analogy makes the claim unfalsifiable and steals credibility
from the cases where it is actually true.

**Importing a conclusion without the mechanism.** "It worked in physics, so it
will work here" is a failure to do steps 3–7. What transfers is the relation;
the conclusion has to be re-derived in the target.

## A note on graph and embedding methods

Graph neural networks, hyperbolic embeddings, and topological methods are real
techniques with real prerequisites: structured input, a model, training, and
evaluation. A text-only procedure cannot perform them, and standard message-passing
GNNs cannot even distinguish certain non-isomorphic graphs, so "the graph method
proves structural equivalence" overstates what those methods do.

What a text-only procedure *can* do is the thing above: extract entities and
relations, propose a mapping, record the mismatches, and state a prediction. That
is the part of the idea that is actually portable, and it is portable without
borrowing any authority from the machinery.
