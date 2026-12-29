module
public import Lean

public section
open Lean Elab Term

/-- Treat the bytes as an arbitrary string literal in the proof term.
The generator uses only character codes 1 to 126. -/
elab "readGuide " file:str : term => do
  let content ← IO.FS.readFile file.getString
  return mkStrLit content
