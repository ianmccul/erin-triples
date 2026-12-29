module
public import ThreeFront

@[expose] public section
/-! At a joint there are three sources and three targets.
Each source has two options, and each target two possible
predecessors. We generate the local masks by choosing at most
one of each. This gives 17 masks, before applying suffix rules. -/
set_option autoImplicit false
namespace Ringing.Three

def hasP (t : Trail) (r : Row) := decide ((r,plain r) ∈ t)
def hasB (t : Trail) (r : Row) := decide ((r,bob r) ∈ t)
def other (r : Row) : Row := ⟨r.a,r.b,r.c,r.f,r.e,r.g,r.d⟩
def forbidden (r : Row) : Row := ⟨r.c,r.a,r.e,r.b,r.f,r.g,r.d⟩
def sites (r : Row) :=
  [r, other r, other (other r), forbidden r, plain r, bob r]

def modes : List (Bool × Bool) := [(false,false), (true,false), (false,true)]

def localBits := modes.flatMap fun a => modes.flatMap fun b => modes.filterMap fun c =>
  if !(c.1 && b.2) && !(a.1 && c.2) && !(b.1 && a.2) then
    some [a.1 || a.2, b.1 || b.2, c.1 || c.2, c.1 || b.2, a.1 || c.2, b.1 || a.2]
  else none

theorem localBits_mem {a b c : Bool × Bool} (ha : a ∈ modes)
    (hb : b ∈ modes) (hc : c ∈ modes) (j : ¬ (c.1 = true ∧ b.2 = true))
    (k : ¬ (a.1 = true ∧ c.2 = true)) (l : ¬ (b.1 = true ∧ a.2 = true)) :
    [a.1 || a.2, b.1 || b.2, c.1 || c.2, c.1 || b.2, a.1 || c.2, b.1 || a.2]
    ∈ localBits := by
  refine List.mem_flatMap.mpr ⟨a, ha, List.mem_flatMap.mpr
    ⟨b, hb, List.mem_filterMap.mpr ⟨c, hc, ?_⟩⟩⟩
  simp [not_and, Bool.not_eq_true] at j k l ⊢
  grind

variable {t : Trail}

theorem Circuit.depart (e : Circuit t) (v : ∀ a ∈ src t, Valid a) (a : Row) :
    live t a = (hasP t a || hasB t a) ∧ (hasP t a,hasB t a) ∈ modes := by
  constructor
  · apply Bool.eq_iff_iff.mpr
    simp only [live_iff, Bool.or_eq_true, hasP, hasB, decide_eq_true_eq]
    constructor
    · intro h
      obtain ⟨b, ab⟩ := from_src h
      rcases e.slow a b ab with rfl | rfl
      · exact Or.inl ab
      · exact Or.inr ab
    · rintro (h | h) <;> exact step_src h
  · have ne : ¬ (hasP t a = true ∧ hasB t a = true) := by
      simp only [hasP, hasB, decide_eq_true_eq]
      rintro ⟨p,b⟩
      exact dest_diff (v a (step_src p)) (e.out p b)
    cases hp : hasP t a <;> cases hb : hasB t a <;> simp [modes] <;> grind

theorem Circuit.arrive (e : Circuit t) (v : ∀ a ∈ src t, Valid a) (b : Row) :
    live t b = (hasP t (beforeP b) || hasB t (beforeB b)) ∧
    ¬ (hasP t (beforeP b) = true ∧ hasB t (beforeB b) = true) := by
  have ip : hasP t (beforeP b) = true ↔ (beforeP b,b) ∈ t := by
    simp only [hasP, decide_eq_true_eq]; rw [back_plain]
  have ib : hasB t (beforeB b) = true ↔ (beforeB b,b) ∈ t := by
    simp only [hasB, decide_eq_true_eq]; rw [back_bob]
  constructor
  · apply Bool.eq_iff_iff.mpr
    simp only [live_iff, Bool.or_eq_true, ip, ib]
    constructor
    · intro h
      obtain ⟨a, ab⟩ := e.to_src h
      rcases e.slow a b ab with rfl | rfl
      · exact Or.inl ab
      · exact Or.inr ab
    · rintro (h | h) <;> exact e.step_dst h
  · rw [ip, ib]
    rintro ⟨p,d⟩
    exact origin_diff (v b (e.step_dst p)) (e.incoming p d)

theorem Circuit.legal (e : Circuit t) (v : ∀ a ∈ src t, Valid a) (r : Row) :
    (sites r).map (live t) ∈ localBits := by
  obtain ⟨e0, h0⟩ := e.depart v r
  obtain ⟨e1, h1⟩ := e.depart v (other r)
  obtain ⟨e2, h2⟩ := e.depart v (other (other r))
  obtain ⟨f0, j0⟩ := e.arrive v (forbidden r)
  obtain ⟨f1, j1⟩ := e.arrive v (plain r)
  obtain ⟨f2, j2⟩ := e.arrive v (bob r)
  have a0 : beforeP (forbidden r) = other (other r) := rfl
  have a1 : beforeP (plain r) = r := rfl
  have a2 : beforeP (bob r) = other r := rfl
  have b0 : beforeB (forbidden r) = other r := rfl
  have b1 : beforeB (plain r) = other (other r) := rfl
  have b2 : beforeB (bob r) = r := rfl
  rw [a0,b0] at f0 j0
  rw [a1,b1] at f1 j1
  rw [a2,b2] at f2 j2
  simp only [sites, List.map_cons, List.map_nil]
  rw [e0, e1, e2, f0, f1, f2]
  exact localBits_mem h0 h1 h2 j0 j1 j2

theorem Circuit.otherP (e : Circuit t) {r : Row} (vr : Valid r) (p : (r,plain r) ∈ t)
    (h : bob r ∈ src t) : beforeP (bob r) ∈ src t := by
  obtain ⟨a,ha⟩ := e.to_src h
  rcases e.slow _ _ ha with u | u
  · rw [u, plain_back]
    exact step_src ha
  · have eq : r = a := congrArg beforeB u
    subst a
    exact False.elim (dest_diff vr (e.out p ha))

theorem Circuit.otherB (e : Circuit t) {r : Row} (vr : Valid r) (b : (r,bob r) ∈ t)
    (h : plain r ∈ src t) : beforeB (plain r) ∈ src t := by
  obtain ⟨a,ha⟩ := e.to_src h
  rcases e.slow _ _ ha with u | u
  · have eq : r = a := congrArg beforeP u
    subst a
    exact False.elim (dest_diff vr (e.out ha b))
  · rw [u, bob_back]
    exact step_src ha

end Ringing.Three
