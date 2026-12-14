import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Analysis.SpecialFunctions.Complex.Circle
import Mathlib.Data.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# EISKKA Photonic Refinement Core

Consolidated netlist semantics, unitarity certificates, and routing primitives.
The PhysLib optical bridge (Layer P) is deferred to a separate module so that
the netlist layer compiles independently.

Lean pin for this isolated EIS compile experiment: v4.36.0 (Mathlib v4.36.0).
-/

namespace EISKKA

-- ---------------------------------------------------------------------------
-- 1. Ports and specifications
-- ---------------------------------------------------------------------------

abbrev Port (n : ℕ) := EuclideanSpace ℂ (Fin n)

abbrev PhotonicSpec (m n : ℕ) := (Port m → Port n) → Prop

def unitarySpec (n : ℕ) : PhotonicSpec n n :=
  fun S => ∀ p : Port n, ‖S p‖ = ‖p‖

def passiveSpec (m n : ℕ) : PhotonicSpec m n :=
  fun S => ∀ p : Port m, ‖S p‖ ≤ ‖p‖

-- ---------------------------------------------------------------------------
-- 2. Components and netlists
-- ---------------------------------------------------------------------------

structure PhotonicComponent (m n : ℕ) where
  name : String
  scattering : Port m → Port n
  linear : ∀ (a b : Port m) (c : ℂ),
    scattering (c • a + b) = c • scattering a + scattering b

inductive PhotonicNetlist : ℕ → ℕ → Type where
  | atom {m n : ℕ} : PhotonicComponent m n → PhotonicNetlist m n
  | seq  {m k n : ℕ} : PhotonicNetlist m k → PhotonicNetlist k n → PhotonicNetlist m n
  | par  {m₁ n₁ m₂ n₂ : ℕ} :
      PhotonicNetlist m₁ n₁ → PhotonicNetlist m₂ n₂ →
      PhotonicNetlist (m₁ + m₂) (n₁ + n₂)

def Port.splitLeft {m₁ m₂ : ℕ} (p : Port (m₁ + m₂)) : Port m₁ :=
  WithLp.toLp 2 (fun i => p (Fin.castAdd m₂ i))

def Port.splitRight {m₁ m₂ : ℕ} (p : Port (m₁ + m₂)) : Port m₂ :=
  WithLp.toLp 2 (fun j => p (Fin.natAdd m₁ j))

def Port.append {n₁ n₂ : ℕ} (p₁ : Port n₁) (p₂ : Port n₂) : Port (n₁ + n₂) :=
  WithLp.toLp 2 (Fin.addCases p₁ p₂)

def PhotonicNetlist.semantics {m n : ℕ} :
    PhotonicNetlist m n → (Port m → Port n)
  | .atom c => c.scattering
  | .seq a b => fun p => b.semantics (a.semantics p)
  | .par a b => fun p =>
      Port.append
        (a.semantics (Port.splitLeft p))
        (b.semantics (Port.splitRight p))

def refines {m n : ℕ} (N : PhotonicNetlist m n) (spec : PhotonicSpec m n) : Prop :=
  spec N.semantics

-- ---------------------------------------------------------------------------
-- 3. Compositional unitarity (sequential and parallel)
-- ---------------------------------------------------------------------------

theorem seq_preserves_unitary {n : ℕ}
    (N₁ N₂ : PhotonicNetlist n n)
    (h₁ : refines N₁ (unitarySpec n))
    (h₂ : refines N₂ (unitarySpec n)) :
    refines (PhotonicNetlist.seq N₁ N₂) (unitarySpec n) := by
  change ∀ p : Port n, ‖N₂.semantics (N₁.semantics p)‖ = ‖p‖
  intro p
  rw [h₂ (N₁.semantics p), h₁ p]

theorem par_preserves_unitary {m₁ m₂ : ℕ}
    (N₁ : PhotonicNetlist m₁ m₁) (N₂ : PhotonicNetlist m₂ m₂)
    (h₁ : refines N₁ (unitarySpec m₁))
    (h₂ : refines N₂ (unitarySpec m₂)) :
    refines (PhotonicNetlist.par N₁ N₂) (unitarySpec (m₁ + m₂)) := by
  change ∀ p : Port (m₁ + m₂),
    ‖Port.append (N₁.semantics (Port.splitLeft p))
      (N₂.semantics (Port.splitRight p))‖ = ‖p‖
  intro p
  let x : Port m₁ := N₁.semantics (Port.splitLeft p)
  let y : Port m₂ := N₂.semantics (Port.splitRight p)
  have h_append : ‖Port.append x y‖ ^ 2 = ‖x‖ ^ 2 + ‖y‖ ^ 2 := by
    simp only [EuclideanSpace.norm_sq_eq, Fin.sum_univ_add]
    simp [Port.append, Fin.addCases_left, Fin.addCases_right]
  have h_input : ‖p‖ ^ 2 =
      ‖Port.splitLeft p‖ ^ 2 + ‖Port.splitRight p‖ ^ 2 := by
    simp only [EuclideanSpace.norm_sq_eq, Fin.sum_univ_add]
    simp [Port.splitLeft, Port.splitRight]
  have h₁' : ‖x‖ = ‖Port.splitLeft p‖ := h₁ (Port.splitLeft p)
  have h₂' : ‖y‖ = ‖Port.splitRight p‖ := h₂ (Port.splitRight p)
  have h_sq : ‖Port.append x y‖ ^ 2 = ‖p‖ ^ 2 := by
    rw [h_append, h₁', h₂', h_input]
  have h_nn : 0 ≤ ‖Port.append x y‖ := norm_nonneg _
  have h_nn' : 0 ≤ ‖p‖ := norm_nonneg _
  nlinarith
-- ---------------------------------------------------------------------------
-- 4. Concrete components: 50/50 coupler, phase shifter, MZI, routing
-- ---------------------------------------------------------------------------

noncomputable def coupler50Component : PhotonicComponent 2 2 where
  name := "DirectionalCoupler50_50"
  scattering := fun p => WithLp.toLp 2 (fun i =>
    match i with
    | ⟨0, _⟩ => (p 0 + Complex.I * p 1) / (Real.sqrt 2 : ℂ)
    | ⟨1, _⟩ => (Complex.I * p 0 + p 1) / (Real.sqrt 2 : ℂ))
  linear := by
    intro a b c
    ext i
    fin_cases i <;> simp [Pi.add_apply, Pi.smul_apply, smul_eq_mul] <;> ring

noncomputable def coupler50Netlist : PhotonicNetlist 2 2 :=
  PhotonicNetlist.atom coupler50Component

theorem coupler50_refines_unitary :
    refines coupler50Netlist (unitarySpec 2) := by
  unfold refines unitarySpec coupler50Netlist PhotonicNetlist.semantics coupler50Component
  intro p
  have h_sqrt2_ne : (Real.sqrt 2 : ℂ) ≠ 0 := by
    have h_pos : (0 : ℝ) < Real.sqrt 2 := Real.sqrt_pos.mpr (by norm_num)
    exact_mod_cast ne_of_gt h_pos
  have h_sq : ‖((WithLp.toLp 2 (fun i : Fin 2 =>
      match i with
      | ⟨0, _⟩ => (p 0 + Complex.I * p 1) / (Real.sqrt 2 : ℂ)
      | ⟨1, _⟩ => (Complex.I * p 0 + p 1) / (Real.sqrt 2 : ℂ) )) : Port 2)‖ ^ 2 = ‖p‖ ^ 2 := by
    rw [EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
    -- The Euclidean norm expansion produces squared complex norms, not normSq.
    -- Convert them explicitly before applying the complex normSq algebra.
    simp_rw [← Complex.normSq_eq_norm_sq]
    simp only [Fin.sum_univ_two, Fin.zero_eta, Fin.mk_one, Complex.normSq_div,
      Complex.normSq_ofReal, Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
    -- Expand the two complex normSq expressions into real and imaginary parts.
    simp only [Complex.normSq_apply, Complex.add_re, Complex.add_im,
      Complex.mul_re, Complex.mul_im, Complex.I_re, Complex.I_im]
    -- Normalize the shared inverse-square coefficient before polynomial closure.
    have hcoef : (Real.sqrt 2 : ℝ)⁻¹ ^ 2 * 2 = 1 := by
      rw [inv_pow, Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
      norm_num
    trace_state
    simp_rw [← mul_assoc, hcoef]
    ring
  nlinarith [norm_nonneg p,
    norm_nonneg ((WithLp.toLp 2 (fun i : Fin 2 =>
      match i with
      | ⟨0, _⟩ => (p 0 + Complex.I * p 1) / (Real.sqrt 2 : ℂ)
      | ⟨1, _⟩ => (Complex.I * p 0 + p 1) / (Real.sqrt 2 : ℂ) )) : Port 2)]

noncomputable def phaseShifterComponent (angle : ℝ) : PhotonicComponent 2 2 where
  name := "PhaseShifter2"
  scattering := fun p => WithLp.toLp 2 (fun i =>
    match i with
    | ⟨0, _⟩ => Complex.exp (Complex.I * (angle : ℂ)) * p 0
    | ⟨1, _⟩ => p 1)
  linear := by
    intro a b c
    ext i
    fin_cases i <;> simp [Pi.add_apply, Pi.smul_apply, smul_eq_mul] <;> ring

noncomputable def phaseShifterNetlist (angle : ℝ) : PhotonicNetlist 2 2 :=
  PhotonicNetlist.atom (phaseShifterComponent angle)

theorem phaseShifter_refines_unitary (angle : ℝ) :
    refines (phaseShifterNetlist angle) (unitarySpec 2) := by
  unfold refines unitarySpec phaseShifterNetlist PhotonicNetlist.semantics phaseShifterComponent
  intro p
  have h_exp_norm : ‖Complex.exp (Complex.I * (angle : ℂ))‖ = 1 := by
    rw [mul_comm]
    exact Complex.norm_exp_ofReal_mul_I angle
  have h_sq : ‖((WithLp.toLp 2 (fun i : Fin 2 =>
      match i with
      | ⟨0, _⟩ => Complex.exp (Complex.I * (angle : ℂ)) * p 0
      | ⟨1, _⟩ => p 1 )) : Port 2)‖ ^ 2 = ‖p‖ ^ 2 := by
    rw [EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
    simp only [Fin.sum_univ_two, Fin.zero_eta, Fin.mk_one, norm_mul, h_exp_norm, one_mul]
  nlinarith [norm_nonneg p,
    norm_nonneg ((WithLp.toLp 2 (fun i : Fin 2 =>
      match i with
      | ⟨0, _⟩ => Complex.exp (Complex.I * (angle : ℂ)) * p 0
      | ⟨1, _⟩ => p 1 )) : Port 2)]

noncomputable def mziBlockNetlist (theta phi : ℝ) : PhotonicNetlist 2 2 :=
  PhotonicNetlist.seq
    (PhotonicNetlist.seq
      (PhotonicNetlist.seq coupler50Netlist (phaseShifterNetlist theta))
      coupler50Netlist)
    (phaseShifterNetlist phi)

theorem mziBlock_refines_unitary (theta phi : ℝ) :
    refines (mziBlockNetlist theta phi) (unitarySpec 2) := by
  unfold mziBlockNetlist
  apply seq_preserves_unitary
  · apply seq_preserves_unitary
    · apply seq_preserves_unitary
      · exact coupler50_refines_unitary
      · exact phaseShifter_refines_unitary theta
    · exact coupler50_refines_unitary
  · exact phaseShifter_refines_unitary phi

def waveguideId1Component : PhotonicComponent 1 1 where
  name := "WaveguideId1"
  scattering := fun p => p
  linear := fun _ _ _ => rfl

def waveguideId1Netlist : PhotonicNetlist 1 1 :=
  PhotonicNetlist.atom waveguideId1Component

theorem waveguideId1_refines_unitary :
    refines waveguideId1Netlist (unitarySpec 1) := by
  intro p
  simp [refines, unitarySpec, waveguideId1Netlist, PhotonicNetlist.semantics,
        waveguideId1Component]

def swapComponent : PhotonicComponent 2 2 where
  name := "Swap2"
  scattering := fun p => WithLp.toLp 2 (fun i =>
    match i with
    | ⟨0, _⟩ => p 1
    | ⟨1, _⟩ => p 0)
  linear := by
    intro a b c
    ext i
    fin_cases i <;> simp [Pi.add_apply, Pi.smul_apply]

def swapNetlist : PhotonicNetlist 2 2 :=
  PhotonicNetlist.atom swapComponent

theorem swap_refines_unitary :
    refines swapNetlist (unitarySpec 2) := by
  unfold refines unitarySpec swapNetlist PhotonicNetlist.semantics swapComponent
  intro p
  have h_sq : ‖((WithLp.toLp 2 (fun i : Fin 2 =>
      match i with
      | ⟨0, _⟩ => p 1
      | ⟨1, _⟩ => p 0 )) : Port 2)‖ ^ 2 = ‖p‖ ^ 2 := by
    rw [EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
    simp only [Fin.sum_univ_two, Fin.zero_eta, Fin.mk_one]
    ring
  nlinarith [norm_nonneg p,
    norm_nonneg ((WithLp.toLp 2 (fun i : Fin 2 =>
      match i with
      | ⟨0, _⟩ => p 1
      | ⟨1, _⟩ => p 0 )) : Port 2)]

def crossing4x4Component : PhotonicComponent 4 4 where
  name := "Crossing4x4"
  scattering := fun p => WithLp.toLp 2 (fun i =>
    match i with
    | ⟨0, _⟩ => p 0
    | ⟨1, _⟩ => p 2
    | ⟨2, _⟩ => p 1
    | ⟨3, _⟩ => p 3)
  linear := by
    intro a b c
    ext i
    fin_cases i <;> simp [Pi.add_apply, Pi.smul_apply]

def crossing4x4Netlist : PhotonicNetlist 4 4 :=
  PhotonicNetlist.atom crossing4x4Component

theorem crossing4x4_refines_unitary :
    refines crossing4x4Netlist (unitarySpec 4) := by
  unfold refines unitarySpec crossing4x4Netlist PhotonicNetlist.semantics crossing4x4Component
  intro p
  -- squared-norm is invariant under the permutation (0,1,2,3) ↦ (0,2,1,3)
  have h_sq : ‖((WithLp.toLp 2 (fun i : Fin 4 =>
      match i with
      | ⟨0, _⟩ => p 0
      | ⟨1, _⟩ => p 2
      | ⟨2, _⟩ => p 1
      | ⟨3, _⟩ => p 3 )) : Port 4)‖ ^ 2 = ‖p‖ ^ 2 := by
    rw [EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq]
    apply Finset.sum_bij (fun i _ =>
      match i with
      | ⟨0, _⟩ => (0 : Fin 4)
      | ⟨1, _⟩ => (2 : Fin 4)
      | ⟨2, _⟩ => (1 : Fin 4)
      | ⟨3, _⟩ => (3 : Fin 4))
    · intro i _; fin_cases i <;> simp
    · intro i _ j _ h; fin_cases i <;> fin_cases j <;> simp_all
    · intro b _; use (match b with
        | ⟨0, _⟩ => (0 : Fin 4)
        | ⟨1, _⟩ => (2 : Fin 4)
        | ⟨2, _⟩ => (1 : Fin 4)
        | ⟨3, _⟩ => (3 : Fin 4)); fin_cases b <;> simp
    · intro i _; fin_cases i <;> simp
  nlinarith [norm_nonneg p,
    norm_nonneg ((WithLp.toLp 2 (fun i : Fin 4 =>
      match i with
      | ⟨0, _⟩ => p 0
      | ⟨1, _⟩ => p 2
      | ⟨2, _⟩ => p 1
      | ⟨3, _⟩ => p 3 )) : Port 4)]

-- ---------------------------------------------------------------------------
-- 5. 4×4 Clements mesh (unitarity only; universality NOT claimed)
-- ---------------------------------------------------------------------------

noncomputable def clementsInnerLayer4 (theta phi : ℝ) : PhotonicNetlist 4 4 :=
  PhotonicNetlist.par waveguideId1Netlist
    (PhotonicNetlist.par (mziBlockNetlist theta phi) waveguideId1Netlist)

theorem clementsInnerLayer4_refines_unitary (theta phi : ℝ) :
    refines (clementsInnerLayer4 theta phi) (unitarySpec 4) := by
  unfold clementsInnerLayer4
  exact par_preserves_unitary _ _
    waveguideId1_refines_unitary
    (par_preserves_unitary _ _
      (mziBlock_refines_unitary theta phi)
      waveguideId1_refines_unitary)

noncomputable def clements4x4Netlist (θ φ : Fin 6 → ℝ) : PhotonicNetlist 4 4 :=
  let col1 := PhotonicNetlist.par
    (mziBlockNetlist (θ 0) (φ 0))
    (mziBlockNetlist (θ 1) (φ 1))
  let col2 := clementsInnerLayer4 (θ 2) (φ 2)
  let col3 := PhotonicNetlist.par
    (mziBlockNetlist (θ 3) (φ 3))
    (mziBlockNetlist (θ 4) (φ 4))
  let col4 := clementsInnerLayer4 (θ 5) (φ 5)
  PhotonicNetlist.seq (PhotonicNetlist.seq (PhotonicNetlist.seq col1 col2) col3) col4

/-- Unitarity of the 4×4 mesh. This proves energy conservation.
    It does NOT claim universality — see the Tian flow, which replaces
    this mesh with the Softmax-free interference kernel. -/
theorem clements4x4_refines_unitary (θ φ : Fin 6 → ℝ) :
    refines (clements4x4Netlist θ φ) (unitarySpec 4) := by
  dsimp only [clements4x4Netlist]
  apply seq_preserves_unitary
  · apply seq_preserves_unitary
    · apply seq_preserves_unitary
      · exact par_preserves_unitary _ _
          (mziBlock_refines_unitary (θ 0) (φ 0))
          (mziBlock_refines_unitary (θ 1) (φ 1))
      · exact clementsInnerLayer4_refines_unitary (θ 2) (φ 2)
    · exact par_preserves_unitary _ _
        (mziBlock_refines_unitary (θ 3) (φ 3))
        (mziBlock_refines_unitary (θ 4) (φ 4))
  · exact clementsInnerLayer4_refines_unitary (θ 5) (φ 5)

-- ---------------------------------------------------------------------------
-- 6. GDSII extraction (minimal, computable)
-- ---------------------------------------------------------------------------

structure GDSShape where
  layer    : ℕ
  datatype : ℕ
  points   : List (ℚ × ℚ)
  deriving DecidableEq, Repr

structure GDSLayout where
  cells : List (String × List GDSShape)
  top   : String
  deriving DecidableEq, Repr

def CouplerWellFormed : List GDSShape → Prop
  | [] => True
  | s :: rest => s.layer = 10 ∧ s.datatype = 1 ∧ CouplerWellFormed rest

noncomputable def extractShapes2 : List GDSShape → Option (PhotonicNetlist 2 2)
  | [] => some coupler50Netlist
  | s :: rest =>
      if s.layer == 10 && s.datatype == 1 then
        match extractShapes2 rest with
        | some net => some (PhotonicNetlist.seq coupler50Netlist net)
        | none => none
      else none

theorem extractShapes2_total
    (shapes : List GDSShape) (h : CouplerWellFormed shapes) :
    ∃ N, extractShapes2 shapes = some N := by
  induction shapes with
  | nil => exact ⟨coupler50Netlist, rfl⟩
  | cons s rest ih =>
      rcases h with ⟨h_layer, h_dtype, h_rest⟩
      have h_rest_total := ih h_rest
      rcases h_rest_total with ⟨N, hN⟩
      refine ⟨PhotonicNetlist.seq coupler50Netlist N, ?_⟩
      simp [extractShapes2, h_layer, h_dtype, hN]

end EISKKA