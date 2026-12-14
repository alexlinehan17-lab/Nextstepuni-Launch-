# Classical Studies: second reading for filing (helper task)

You are a second reader. You are given a file of exam question parts from Leaving Certificate Classical Studies
papers (the ten-topic paper). For each one, decide independently under which ONE heading of the current course the
part belongs, by what THAT PART asks (never by the topic's name alone, never by the question above it alone).

Hard rules: read only the packet file named in your prompt. Do NOT open any other file under
`~/Documents/NextStepUni-MarkBank-Lanes-20261104/classical-studies/findings/` and do not search the repository for
how these or similar cards are filed: your reading must be your own. Edit nothing except your one output file. No
git, npm, network.

The headings: `funerary-practices`, `greek-drama`, `mythology`, `philosophy`, `power-and-identity`,
`roman-spectacle`, `temples`, `world-of-heroes`, `art-and-material-culture`.
What each covers in this paper:
- `power-and-identity`: history and politics, leaders and their image: Athens at War (Thucydides), Alexander,
  the late Roman Republic (Cicero, Caesar, Pompey, Catiline, Clodius), the Roman historians (Tacitus, Suetonius),
  Augustan writers on Rome and on themselves (Livy, Propertius, Horace's journey); Roman towns, houses, forums,
  arches, columns, portraits and mosaics of daily life.
- `funerary-practices`: burial, honouring the dead, grave statues and grave markers, funeral vases, funeral speeches.
- `greek-drama`: the Greek plays (Sophocles, Euripides, Aeschylus, Aristophanes).
- `world-of-heroes`: epic: Homer, Virgil's Aeneid, the Tain.
- `mythology`: a myth told for its own sake (Ovid, Virgil's Orpheus and Eurydice), or a vase, painting, sculpture
  or mosaic where the part is about the myth it shows.
- `philosophy`: Socrates and Plato; Cicero's philosophical writing; Horace's advice on how to live or on death.
- `temples`: Greek and Roman temples, architecture and its orders, and Greek sculpture in general.
- `roman-spectacle`: amphitheatres, theatres, circuses, baths, games.
- `art-and-material-culture`: use only where no heading above fits a part about an object or an artwork.

Each packet entry has `id`, `questionRef` ("2019 HL Topic 8(i) Q(a)"; the Topic number is the paper's section:
1 Athens at War, 2 Alexander the Great, 3 Life and Thought in the Late Roman Republic, 4 Roman Historians,
5 Greek Drama, 6 Ancient Epic, 7 Writers of the Augustan Age, 8 Art and Architecture in Greek Society,
9 The Philosopher in Society, 10 Roman Art and Architecture), `stem` (lead-in and earlier parts) and `questionText`.

Output: write `{"filing": {"<id>": "<heading>", ...}}` naming every id in the packet to the output path given in
your prompt. Final message: the output path and the count. Nothing else.
