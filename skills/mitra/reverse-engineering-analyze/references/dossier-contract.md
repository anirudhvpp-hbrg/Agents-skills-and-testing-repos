# Dossier contract

A REA report is an input, not a deliverable. REA names what a file is (format, hashes, sections, imports, recovered functions, Go module paths). It does not say how the program works, how to rebuild it, or how to make it better. Every analysis MITRA delivers is a dossier that a stranger can rebuild from, and that ends in an elevation rather than a description.

## The test

Hand the dossier to someone who has never seen the original. If they can rebuild a working equivalent from it alone, it passes. If they would still need the binary, the source repo, or MITRA, it fails and is not delivered.

## The nine sections, in this order

1. **What it is, in one paragraph.** Purpose, language, runtime, entry point, and the one sentence a reader needs before anything else. Hashes and size go in a table under it, not in the paragraph.
2. **How it is built.** The toolchain, the build command, and every dependency with its version. For a Go binary the module paths and versions are embedded; quote them and cite the evidence item. A dependency list without versions fails this section.
3. **How it behaves.** The startup sequence, the command or request surface, and the data flow, reconstructed from evidence. Each claim is labelled Observed (read from the file), Derived (follows from an import or a string), or Inferred (a reading, named as such). An unlabelled claim is an invented one.
4. **The parts that matter.** The functions and modules that carry the behaviour, named, with what each does in one line. Not the 20,000 recovered functions; the ones a rebuilder needs. The rest is a count plus where the full listing lives.
5. **What is missing or weak.** Protections absent, error paths that fail open, limits hardcoded, behaviour that only works on one platform. Each item says what breaks because of it.
6. **Rebuild.** The exact commands, in order, that produce a working equivalent, and the check that proves it works (a command and the output it must give). If a step cannot be given exactly, say what evidence is missing rather than inventing it.
7. **Elevation.** The smallest change that makes the rebuilt version better than the original, chosen against the weaknesses in section 5. State what it improves, what it costs, and how to prove the improvement. One elevation, not a wishlist.
8. **What was not established.** The list of things the analysis could not settle, each with the one probe that would settle it.
9. **Provenance.** Tool and version, the file hash, the date, and which sections rest on evidence versus inference.

## Rules

- REA's capability and rule hits are hypotheses, not findings. `SetThreadContext` imported by a Go binary is the Go runtime, not process injection; `gets` in a Go binary is a string, not CWE-242. A dossier that repeats a scanner flag without checking it against the runtime fails.
- Do not paste REA's function dump, call graph or string sample into the dossier. Cite the REA report by path for the raw listing.
- Never write a dossier that only restates REA. If sections 6 and 7 cannot be written, the analysis is not finished.
- The elevation must be buildable from the dossier. "Add better logging" is not an elevation; a named change with a proof is.
