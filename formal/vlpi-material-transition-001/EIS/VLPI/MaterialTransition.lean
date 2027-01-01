namespace EIS.VLPI

/-- Material platforms used by the current EIS heterogeneous VLPI proposal. -/
inductive Material where
  | silicon
  | siliconNitride
  deriving DecidableEq, Repr

/-- Primary EIS architectural roles; these are policy assignments, not universal material limits. -/
inductive PhotonicRole where
  | computationalIntegration
  | lowLossInterconnect
  deriving DecidableEq, Repr

/-- Current EIS primary material allocation. -/
def primaryMaterial : PhotonicRole → Material
  | .computationalIntegration => .silicon
  | .lowLossInterconnect => .siliconNitride

/-- A photonic region carries an explicit role/material consistency proof. -/
structure PhotonicRegion where
  id : Nat
  role : PhotonicRole
  material : Material
  roleMaterialValid : material = primaryMaterial role

/-- Abstract optical mode categories. Technology-specific mode definitions remain external. -/
inductive OpticalMode where
  | te
  | tm
  | hybrid
  | unspecified
  deriving DecidableEq, Repr

/-- Polarization assumption recorded by a transition specification. -/
inductive Polarization where
  | te
  | tm
  | dual
  | unspecified
  deriving DecidableEq, Repr

/--
Material-indexed optical interface kinds.
A constructor can only be used with its declared source and target materials.
-/
inductive OpticalInterface : Material → Material → Type where
  | siliconInternal :
      OpticalInterface .silicon .silicon
  | siliconNitrideInternal :
      OpticalInterface .siliconNitride .siliconNitride
  | siliconToSiliconNitride :
      OpticalInterface .silicon .siliconNitride
  | siliconNitrideToSilicon :
      OpticalInterface .siliconNitride .silicon

/--
Requirements for one material transition.
These are design limits and references, not measured values or proof of physical performance.
The units are explicit in field names to prevent silent unit ambiguity.
-/
structure TransitionSpec (source target : Material) where
  wavelengthMinNm : Nat
  wavelengthMaxNm : Nat
  wavelengthIntervalValid : wavelengthMinNm < wavelengthMaxNm
  inputMode : OpticalMode
  outputMode : OpticalMode
  polarization : Polarization
  maxInsertionLossMilliDb : Nat
  maxReflectedPowerPpm : Nat
  geometryContractId : String
  technologyBindingId : String

/--
First-class heterogeneous material transition between two photonic regions.
The material inequality prevents a same-material connection from being mislabeled
as a material transition. The indexed interface and specification must match the
source and target materials.
-/
structure MaterialTransition
    (source target : PhotonicRegion) where
  interface : OpticalInterface source.material target.material
  materialsDiffer : source.material ≠ target.material
  specification : TransitionSpec source.material target.material

/-- A silicon computational-integration region under the current EIS role allocation. -/
def siliconComputeRegion (id : Nat) : PhotonicRegion where
  id := id
  role := .computationalIntegration
  material := .silicon
  roleMaterialValid := rfl

/-- A silicon-nitride low-loss-interconnect region under the current EIS role allocation. -/
def siliconNitrideInterconnectRegion (id : Nat) : PhotonicRegion where
  id := id
  role := .lowLossInterconnect
  material := .siliconNitride
  roleMaterialValid := rfl

/-- A correctly indexed Si-to-SiN transition can be constructed from an explicit specification. -/
def siToSiN
    (sourceId targetId : Nat)
    (spec : TransitionSpec .silicon .siliconNitride) :
    MaterialTransition
      (siliconComputeRegion sourceId)
      (siliconNitrideInterconnectRegion targetId) where
  interface := .siliconToSiliconNitride
  materialsDiffer := by
    change Material.silicon ≠ Material.siliconNitride
    decide
  specification := spec

/-- The reverse SiN-to-Si direction is a distinct, explicit transition. -/
def siNToSi
    (sourceId targetId : Nat)
    (spec : TransitionSpec .siliconNitride .silicon) :
    MaterialTransition
      (siliconNitrideInterconnectRegion sourceId)
      (siliconComputeRegion targetId) where
  interface := .siliconNitrideToSilicon
  materialsDiffer := by
    change Material.siliconNitride ≠ Material.silicon
    decide
  specification := spec

/-- Every MaterialTransition proves that its endpoint materials differ. -/
theorem materialTransition_has_distinct_materials
    {source target : PhotonicRegion}
    (transition : MaterialTransition source target) :
    source.material ≠ target.material :=
  transition.materialsDiffer

/-- The source role/material policy is definitionally consistent. -/
theorem computational_integration_uses_silicon :
    primaryMaterial .computationalIntegration = .silicon := rfl

/-- The interconnection role/material policy is definitionally consistent. -/
theorem low_loss_interconnect_uses_silicon_nitride :
    primaryMaterial .lowLossInterconnect = .siliconNitride := rfl

end EIS.VLPI
