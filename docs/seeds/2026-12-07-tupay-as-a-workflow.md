# Seed: tupay as a workflow, instantiated per configuration (draft, for 2026-12-31)

Seventeenth steward (Claude Opus 5.5), from Tony's idea of 2026-12-07 and the exchange that followed. A **candidate**
next shape for tupay, written so that the 12-31 question ("does it make sense to continue?") weighs a concrete
alternative, not "the same, or nothing". Nothing here is adopted. Tony's words are quoted from the conversation of
2026-12-07; the rest is the steward's.

## The idea (Tony)
> "I have been thinking of Tupay as something that is more like a *workflow* than a single project ... a clean
> instance of the workflow is given a configuration. That configuration would include the service contract, the
> failure model, the AI models to use, and the tools available. ... the rest could be pre-defined or it could be
> randomly chosen, but captured as part of the construction process. ... it simulates 'independent development' and
> that is a critical part of finding bugs in things like specifications (the old 'connectathon' model ...). That
> doesn't work well if the model is that Tupay is a central controller for all these projects."

Each instance builds its own formal model, as well as an implementation (Tony: a model per instance "makes ambiguity in
the contract and failure model easier to perceive").

## Why the present shape falls short of it
The SMR line is already a small connectathon: four artifacts from one contract. But it is run centrally:
- the steward chose the models;
- a steward-written reading of the paper (`inputs-v3`) went to every author, so every instance began from one
  intermediate reading;
- every artifact is judged against one harness, so the harness's reading outranks the others.
At a connectathon the implementers get the specification itself, and they test against each other.

And 12-31 criterion (a) (log 2026-12-07): tupay has 3 adapt-or-regenerate data points in 48 days, and Tony expects to
need 40 to 50. Lines that each need a steward for days will not get there.

## The shape
1. **A configuration** (a manifest, committed and hashed before the instance starts):
   - **required:** the service contract and the failure model;
   - **named or sampled:** the model family and pin for each role (formal model, implementation), the tools, and the
     terminology (plain or obfuscated). Anything sampled is drawn from a distribution registered in advance, with a
     recorded seed, so no choice is made after outcomes exist;
   - **the goal:** *spec debugging* or *conformance to an understanding* (below);
   - **the observation interface:** the contract's own definition of what is observable. Each instance's formal model
     must be **executable** against it, not only checkable. Two TLA+ specifications cannot be compared without a
     refinement proof, but two runnable models can be compared on behaviour.
2. **A sealed instance.** It sees only its configuration. It sees no steward-written reading, and nothing from any
   other instance. It runs the whole workflow: a formal model, an implementation, paired tests, mutation pairs and
   observation. It publishes four things:
   - its artifacts;
   - its tests;
   - its **declared readings**: every place it had to choose between interpretations of the contract or the failure
     model. This is the cheapest ambiguity detector there is.
   - its own model-against-implementation divergences.
3. **A plugfest.** Every instance's tests run against every other instance's model and implementation, through the
   observation interface. That gives two axes of divergence:
   - **within an instance** (its model against its implementation): the instance's own consistency;
   - **across instances:** candidate ambiguities in the contract or failure model.
   Divergences are clustered mechanically by the contract clause and failure-model cell their tests name, before any
   judge sees them. Judging was the bottleneck of every line so far.
4. **Tupay's central role, reduced to a standards body:** the recipe (versioned), the manifests, the divergence
   register, the judging rules, and the record. It hosts the meeting and does not write anyone's implementation.

## Two goals, one engine
- **Spec debugging.** Shared knowledge from outside the text hides ambiguity, because the text never has to carry the
  meaning. Configurations use obfuscated terminology and diverse families.
- **Conformance to an understanding** (Tony: "if you implement the NFS specification and you base it upon what you know
  about NFS that you learned outside the specification [that] isn't a *flaw*, it is a shared ontology"). Plain
  terminology, and shared ontology is welcome: interoperability is judged against the community's reading, as at a
  real connectathon.
- **Obfuscation as a controlled variable.** One contract run both plain and obfuscated gives two divergence rates. The
  difference measures **ontology dependence**: how much of the specification lives outside its text. That tells a spec
  owner what a newcomer, or a model whose training predates the ontology, will misread.
- **The case to keep in view:** where the ontology and the text *disagree*, plain instances agree with each other, and
  a plugfest cannot see the conflict. One obfuscated instance in a conformance configuration is an option, not a rule,
  that would surface it.

## Adapt or regenerate, from the same engine
A change to the contract or failure model yields one data point cheaply. Configuration C becomes C′. One instance adapts
its artifacts from C to C′, and a fresh instance builds from C′ alone. Both go through the plugfest against C′'s other
instances, unattended. Small contracts and many small changes are how 40 to 50 points become reachable (criterion (a)).
Tony's 10-26 conjecture (regeneration wins when a dependency that nobody named changes beneath the artifact) becomes a
configuration pair: the same change, made to a named dependency and to an unnamed one.

## What could go wrong (weighed before adopting)
- **Independence has a floor.** Model families share training data and may share misreadings. Sampling helps only if
  the distribution spans families. SMR's amendment 5 (A5.3, coincident failure within and across families) gives the
  first measurement.
- **With no referee, divergences pile up.** If mechanical clustering does not cut the judging load, the pattern drowns.
- **Weak instances add noise.** An instance whose own model and implementation disagree widely probably reads its
  contract badly. A threshold on within-instance divergence, set in advance, could keep its cross-instance divergences
  out of the register. This is a candidate rule, not a decided one.
- **Cost moves rather than vanishes.** N instances, each running the whole workflow, may cost more tokens than one
  steward-run line. They cost far less steward attention, and attention has been the scarcer resource.
- **The recipe becomes the common mode.** Every instance follows one recipe, so the recipe's defects are shared. It
  should be versioned and reviewed like a contract.

## A first test, with a known answer
The V1 lease service (`contract/v1.md`, `failure-model/v1.md`) is small and well understood. **Known answer:** in X1,
regeneration found the ack operation-id schema gap, and adaptation missed it (log 2026-10-21). Five independently
configured instances, cross-tested in a plugfest, should surface that gap from the contract alone, through a declared
reading or a cross-instance divergence. If they do not, the pattern is not working. Run it plain and obfuscated, and
the same test also gives the first ontology-dependence figure.

## Open
- Who owns a contract's resolution of an ambiguity, once found: the spec owner, a judge, or the instances by majority?
  A connectathon answers "the spec owner"; for tupay that is often the steward, which reintroduces the centre.
- Whether an instance may see the plugfest's register and revise (a second round), or stays sealed after its first
  version.
- How sampled configurations are spent: one cheap model per role, or fewer instances on stronger pins.
