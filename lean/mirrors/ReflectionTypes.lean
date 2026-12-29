module
public import WideCoverage

@[expose] public section
/-!
Read the starts backwards after an arbitrary naming. We only
need single and triple transpositions. Check the reduction by
exhibiting powers and even changes of name. A reflection of the
wrong parity already fails on the three rotations of rounds.
-/
set_option autoImplicit false
namespace Ringing.Mirror
open Join Three

def fails (g : Name) (r : Row) := !decide (Even (reflect g r))
def impossible (g : Name) :=
  fails g rounds && fails g (rotateFront rounds) &&
  fails g (rotateFront (rotateFront rounds))

def standard (g : Name) := atMostSix.any fun f =>
  links g f single || links g f triple

def goes (r : Row) : Bool :=
  let g := bell r
  !decide r.entries.Nodup || impossible g ||
    (List.range 4).any (fun i => involPower g (2*i)) ||
    (List.range 3).any (fun i => standard (tabulate (power g (2*i+1))))

def coversAll := allRowsCheck goes

variable {n k : Nat} {t : Trail} {xs : List Row} {g : Name}

theorem Reversible.even_power (s : Reversible g t) (m : Nat) :
    Stable (power g (2*m)) t := by
  intro a
  induction m with
  | zero => rfl
  | succ m ih =>
    let r := rename (power g (2*m)) a
    rw [Nat.mul_succ]
    exact ih.trans ((s r).trans (s (reflect g r)))

theorem Reversible.odd_power (s : Reversible g t) (m : Nat) :
    Reversible (power g (2*m+1)) t := by
  intro r
  exact (s.even_power m r).trans (s (rename (power g (2*m)) r))

theorem Reversible.possible (s : Reversible g t) (c : Cover t) :
    impossible g ≠ true := by
  intro h
  have no (a : Row) (p : fails g a = true) : live t a = false := by
    simp only [fails,Bool.not_eq_true',decide_eq_false_iff_not] at p
    exact Bool.eq_false_iff.mpr (fun z => p (c.even _ ((s a).mp ((live_iff t a).mp z))))
  obtain ⟨p,q⟩ := Bool.and_eq_true _ _ |>.mp h
  obtain ⟨a,b⟩ := Bool.and_eq_true _ _ |>.mp p
  have all := c.rotates rounds (by decide)
  simp [no _ a,no _ b,no _ q,Three.One] at all

def Forbidden (g : Name) : Prop := ∀ {k n : Nat} {t : Trail} {xs : List Row},
  Collection k n t xs → AllRows xs → odd n = true → ¬ Reversible g t

theorem reduce (ok : preserves = true) (all : coversAll = true)
    (one : Forbidden single) (three : Forbidden triple)
    (inj : Function.Injective g) : Forbidden g := by
  intro k n t xs c e hn p
  have v := valid_relabel (show Valid rounds by unfold Valid; decide) inj
  have test := checked_rows all (rename g rounds)
  have eq : bell (rename g rounds) = g := tabulated g
  unfold Valid at v
  simp only [goes,v,decide_true,Bool.not_true,Bool.false_or,
    Bool.or_eq_true,eq,tabulated] at test
  rcases test with (z|z)|z
  · exact p.possible ((c.count e.once).1.cover e) z
  · obtain ⟨m,_,u⟩ := List.any_eq_true.mp z
    simp only [involPower,Bool.and_eq_true,decide_eq_true_eq] at u
    exact no_involution c e hn u.1 u.2 (p.even_power m)
  · obtain ⟨m,_,u⟩ := List.any_eq_true.mp z
    obtain ⟨f,hf,h⟩ := List.any_eq_true.mp u
    have good := allowed ok hf
    have d := c.relabelled good
    have ext := good.all _ e
    have take {b : Name} (l : links (power g (2*m+1)) f b = true) :
        Reversible b (relabel f t) :=
      (p.odd_power m).transport good.inj good.onto (link_iff.mp l)
    rcases Bool.or_eq_true _ _ |>.mp h with a|a
    · exact one d ext hn (take a)
    · exact three d ext hn (take a)

#print axioms reduce

/-- Apply the reduction with an arbitrary bell at the start. -/
theorem from_any_row (ans : ∀ f, Function.Injective f → Forbidden f)
    {g : Name} {r : Row} {w : List Six} (v : Valid r)
    (e : Erin w) (h : finish r w = r) (ext : AllRows (rows r w))
    (i : Function.Injective g) : ¬Reversible g (trail r w) := by
  intro s
  let f : Name := fun b => pos r (g (bell r b))
  have hv := pos_injective v
  have inj : Function.Injective f := by
    intro a b q
    have u := congrArg (pos r) (i (hv q))
    simpa only [pos_bell v] using u
  have onto (a : Row) : ∃ z, rename (pos r) z = a :=
    ⟨rename (bell r) a, by simp only [rename,pos_bell v]⟩
  have z : Reversible f (relabel (pos r) (trail r w)) :=
    s.transport hv onto (fun b => by simp only [f,bell_pos v])
  have ex := relabel_extent ext v
  rw [← rows_rename] at ex
  have endRow : finish (rename (pos r) r) w = rename (pos r) r := by rw [finish_rename,h]
  have first : rename (pos r) r = rounds := by
    have a : pos r r.a = 0 := pos_bell v 0
    have b : pos r r.b = 1 := pos_bell v 1
    have c : pos r r.c = 2 := pos_bell v 2
    have d : pos r r.d = 3 := pos_bell v 3
    have l : pos r r.e = 4 := pos_bell v 4
    have p : pos r r.f = 5 := pos_bell v 5
    have q : pos r r.g = 6 := pos_bell v 6
    simp only [rename,rounds,a,b,c,d,l,p,q]
  rw [relabel_trail] at z
  have er : Even (rename (pos r) r) := first.symm ▸ (show Even rounds by decide)
  exact ans f inj (peal er e endRow ex) ex rfl z

#print axioms from_any_row
end Ringing.Mirror
