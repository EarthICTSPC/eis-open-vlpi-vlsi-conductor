import Lake
open Lake DSL

package «eis-pic101-intent» where
  leanOptions := #[⟨`autoImplicit, false⟩]

lean_lib PIC101 where
  roots := #[`MZIIntent]
