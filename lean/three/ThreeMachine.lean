module
public import ThreeSearch

@[expose] public section

/-!
Soundness of the compiled propagation data.

A word gives one possible assignment at a single constraint. Every
surviving global solution supplies a word at each of the 560 constraints.
The test below verifies all transitions, including their side effects,
against these lists of possible words. We do not need the table builder
to be correct or propagation to derive every consequence.
-/
set_option autoImplicit false
namespace Ringing.Three

abbrev Word := List Nat
abbrev Cell := Array (List Word)
abbrev Grid := Array Cell
def cell (g : Grid) (k : Nat) := g.getD k #[]
def opts (g : Grid) (k s : Nat) := (cell g k).getD s []
def FitsAt (g : Grid) (x : Pick) (k s : Nat) : Prop :=
  ∃ w ∈ opts g k s, ∀ l ∈ w, Literal x l
def Fits (g : Grid) (x : Pick) (a : Vec) : Prop :=
  a.size = 560 ∧ ∀ k, k < 560 → FitsAt g x k (at0 a k)
def flip (v : Nat) := if v < 840 then v+840 else v-840

def validMove (db : Vec) (g : Grid) (v r : Nat) : Bool :=
  let k := slot db v r
  k < 560 && (List.range (cell g k).size).all fun s =>
    let t := at0 db (at0 db (v*6+r+1) + s)
    (opts g k s).all fun w =>
      w.contains (flip v) ||
      (t != 0 && (opts g k (t &&& 255)).contains w &&
       (more t []).all fun u => w.contains u)

def validTable (db : Vec) (g : Grid) : Bool :=
  (List.range 1680).all fun v => [0, 2, 4].all fun r => validMove db g v r

variable {x : Pick} {g : Grid} {db a : Vec} {v r k s : Nat}

theorem no_flip (hv : Literal x v) : ¬ Literal x (flip v) := by
  unfold Literal flip at *
  split <;> rename_i h
  · simp [show ¬ v + 840 < 840 by omega, show x v = true by simp [h] at hv; exact hv.2]
  · have h' : v-840 < 840 := by omega
    simp [h', show x (v-840) = false by simp [h] at hv; exact hv.2]

theorem extend_append (n : Nat) (l : List Nat) :
    ∀ q : List Nat, extend n (q ++ l) = extend n q ++ l := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    cases n with
    | zero => intro q; rw [extend, extend]
    | succ n =>
      intro q
      simp only [extend]
      exact ih ((n+1) >>> 11) (by simp only [Nat.shiftRight_eq_div_pow]; omega) ((((n+1) &&& 2047)-1)::q)

theorem more_append (n : Nat) (l : List Nat) : more n l = more n [] ++ l := by
  unfold more
  split
  · simp
  · exact extend_append _ l []

theorem state_bound (hf : FitsAt g x k s) : s < (cell g k).size := by
  obtain ⟨w, hw, _⟩ := hf
  by_cases h : s < (cell g k).size
  · exact h
  · simp [opts, Array.getD, h] at hw

theorem move_sound (ht : validTable db g = true) (ha : Fits g x a)
    (hv : Literal x v) (hr : r ∈ [0, 2, 4]) :
    action db a v r ≠ 0 ∧
    FitsAt g x (slot db v r) (action db a v r &&& 255) ∧
    ∀ u ∈ more (action db a v r) [], Literal x u := by
  have h := List.all_eq_true.mp
    (List.all_eq_true.mp ht v (List.mem_range.mpr hv.1)) r hr
  unfold validMove at h
  simp only [Bool.and_eq_true, decide_eq_true_eq] at h
  have fit := ha.2 _ h.1
  have h' := List.all_eq_true.mp h.2 _ (List.mem_range.mpr (state_bound fit))
  obtain ⟨w, hw, hl⟩ := fit
  have rule := List.all_eq_true.mp h' w hw
  have no : flip v ∉ w := fun e => no_flip hv (hl _ e)
  simp only [Bool.or_eq_true, List.contains_iff_mem, no, false_or, Bool.and_eq_true,
    bne_iff_ne, List.all_eq_true] at rule
  exact ⟨rule.1.1, ⟨w, rule.1.2, hl⟩, fun u hu => hl _ (rule.2 _ hu)⟩

theorem fits_write (ha : Fits g x a) (hs : FitsAt g x k s) :
    Fits g x (write a k s) := by
  refine ⟨by simp [write, ha.1], ?_⟩
  intro j hj
  have lt : j < a.size := by rw [ha.1]; exact hj
  have lt' : j < (write a k s).size := by simp [write, lt]
  have eq : at0 (write a k s) j = if k = j then s else at0 a j := by
    unfold at0 Array.getD
    rw [dite_eq_left lt', dite_eq_left lt]
    exact Array.getElem_setIfInBounds lt
  rw [eq]
  split
  · subst j; exact hs
  · exact ha.2 j hj

def point (a : Vec) (i : Nat) : Bool :=
  i < 840 && at0 a (i/3) == (1 <<< (i%3))

def lit (i : Nat) (b : Bool) := if b then i else i+840

theorem literal_iff {i : Nat} (hi : i < 840) (b : Bool) :
    Literal x (lit i b) ↔ x i = b := by
  cases b <;> simp [Literal, lit, hi, show ¬i+840 < 840 by omega,
    show i+840 < 1680 by omega, show i < 1680 by omega]

def terminal (g : Grid) (bad : Pick → Bool) (a : Vec) : Bool :=
  (List.range 840).all (fun i =>
    (opts g (i/3) (at0 a (i/3))).all fun w => w.contains (lit i (point a i))) &&
  bad (point a)

theorem alive_of_not_bad (bad : Pick → Bool) (outside : ∀ i, 840 ≤ i → x i = false)
    (good : bad x = false) (ha : Fits g x a) : terminal g bad a = false := by
  unfold terminal
  cases h : (List.range 840).all _ with
  | false => rfl
  | true =>
    have e : x = point a := by
      funext i
      by_cases hi : i < 840
      · obtain ⟨w, hw, hl⟩ := ha.2 (i/3) (by omega)
        have hw' := List.all_eq_true.mp (List.all_eq_true.mp h i
          (List.mem_range.mpr hi)) w hw
        exact (literal_iff hi _).mp (hl _ (List.contains_iff_mem.mp hw'))
      · simp [point, hi, outside i (by omega)]
    simp only [← e, good, Bool.and_false]

theorem machine_sound (bad : Pick → Bool) (ht : validTable db g = true)
    (outside : ∀ i, 840 ≤ i → x i = false) (tri : Triple x)
    (good : bad x = false) : Sound db (terminal g bad) x (Fits g x) where
  triple := tri
  nonempty := by
    intro a ha
    simp [Array.isEmpty, ha.1]
  alive := alive_of_not_bad bad outside good
  step := by
    intro a v vs ha hv hvs
    obtain ⟨u, hu, h₀⟩ := move_sound ht ha hv (r := 0) (by simp)
    obtain ⟨z, hz, h₂⟩ := move_sound ht ha hv (r := 2) (by simp)
    obtain ⟨w, hw, h₄⟩ := move_sound ht ha hv (r := 4) (by simp)
    refine ⟨by simp [u, z, w], fits_write (fits_write (fits_write ha hu) hz) hw, ?_⟩
    intro y hy
    rw [more_append, more_append (action db a v 2), more_append (action db a v 4)] at hy
    simp only [List.mem_append] at hy
    rcases hy with h | h | h | h
    · exact h₀ _ h
    · exact h₂ _ h
    · exact h₄ _ h
    · exact hvs _ h

end Ringing.Three
