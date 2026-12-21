import Lean
open Lean Meta
set_option pp.maxSteps 100000
set_option maxHeartbeats 0

def flavor : ConstantInfo → String
 | .thmInfo _ => "theorem"
 | .defnInfo _ => "definition"
 | .inductInfo _ => "inductive"
 | .ctorInfo _ => "constructor"
 | .recInfo _ => "recursor"
 | .opaqueInfo _ => "opaque"
 | .axiomInfo _ => "axiom"
 | .quotInfo _ => "quot"

run_meta do
 let env ← getEnv
 let names := ["Machine","TCFPFormal","Clock","Scan","More","Bounds","Execute"]
 let mut rows := #[]
 for i in [:env.header.moduleNames.size] do
  let mod := env.header.moduleNames[i]!.toString
  unless names.contains mod do continue
  for c in env.header.moduleData[i]!.constants do
   let n := c.name
   if c.type.getUsedConstants.any (fun x => !(env.contains x)) then
     rows := rows.push (Json.mkObj [("name",toJson n.toString),("module",toJson mod),("kind",toJson "compiler"),("type",toJson (toString c.type))])
     continue
   let r ← findDeclarationRangesCore? n
   let loc := r.map fun x => [x.range.pos.line,x.range.pos.column,x.range.endPos.line,x.range.endPos.column]
   let deps := (c.getUsedConstantsAsSet.toList.map toString).mergeSort
   let ax ← if c.isTheorem then collectAxioms n else pure #[]
   let typ ← try pure ((← ppExpr c.type).pretty 90) catch _ => pure ("INTERNAL " ++ toString c.type)
   let (binders,result) ← if typ.startsWith "INTERNAL " then pure (#[],typ) else forallTelescope c.type fun xs body => do
     let mut bs := #[]
     for x in xs do
      let v ← x.fvarId!.getDecl
      bs := bs.push <| Json.mkObj [("name",toJson v.userName.toString),("mode",toJson (reprStr v.binderInfo)),("type",toJson (← ppExpr v.type).pretty)]
     return (bs,(← ppExpr body).pretty 90)
   let doc ← findDocString? env n
   let row := Json.mkObj [("name",toJson n.toString),("module",toJson mod),("kind",toJson (flavor c)),
     ("range",toJson loc),("doc",toJson doc),("type",toJson typ),("result",toJson result),("parameters",toJson binders),
     ("universes",toJson (c.levelParams.map toString)),("uses",toJson deps),
     ("axioms",toJson ((ax.toList.map toString).mergeSort))]
   rows := rows.push row
 IO.FS.writeFile "environment.json" (Json.arr rows).compress
