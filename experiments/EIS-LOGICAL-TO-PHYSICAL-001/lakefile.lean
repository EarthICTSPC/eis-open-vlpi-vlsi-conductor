import Lake
open Lake DSL

package «eis-logical-to-physical» where
  version := v!"0.1.0"

@[default_target]
lean_lib EISLogicalToPhysical

lean_exe exportMziGraph where
  root := `Main
