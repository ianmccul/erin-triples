module
public import PairsSign

@[expose] public section
/-! Claude's comparison can be used when only the set of starts
is invariant. Choose one incoming arrow of each pair by the comparison
at its destination, then duplicate by the involution. -/
set_option autoImplicit false
namespace Ringing.Join
open Three

structure Exchange (g : Bell → Bell) (x y : Bell) : Prop where
  invol : ∀ a, g (g a) = a
  moves : g x = y
  pair : x ≠ y

variable {g : Bell → Bell} {x y : Bell} {a : Row} {t : Trail}

theorem Exchange.inj (e : Exchange g x y) : Function.Injective g := by
  intro i j h
  simpa only [e.invol] using congrArg g h

theorem Exchange.back (e : Exchange g x y) : g y = x := e.moves ▸ e.invol x

theorem Exchange.twice (e : Exchange g x y) (r : Row) : rename g (rename g r) = r := by
  simp only [rename,e.invol]

theorem Exchange.fixed (e : Exchange g x y) : Unchanged g (flips x y) := by
  intro r _
  have eq := flips_map e.inj y x r.d r.e r.f r.g
  rw [e.moves,e.back,flips_exchange x y r.d r.e r.f r.g] at eq
  exact eq

theorem Exchange.wins (e : Exchange g x y) (v : Valid a) :
    winner x y (rename g a) + winner x y a = 1 := by
  have hv := valid_relabel v e.inj
  have px := pos_moved v hv x
  have py := pos_moved v hv y
  rw [e.back] at py
  rw [e.moves] at px
  unfold winner
  rw [py,px]
  exact (comparison (pos a x) (pos a y) (fun h => e.pair (pos_injective v h))).1

def first (x y : Bell) (t : Trail) :=
  t.filter fun a => positive (winner x y) a.2

/-- At any source both legal destinations give the same comparison. -/
theorem first_src (c : Cover t) (ne : x ≠ y) :
    src (first x y t) = (src t).filter (fun a => positive (winner x y) (plain a)) := by
  simp only [src,first,List.filter_map]
  congr 1
  apply List.filter_congr
  rintro ⟨r,s⟩ h
  change positive (winner x y) s = positive (winner x y) (plain r)
  rcases c.circuit.slow _ _ h with p|p
  · rw [p]
  · have v := (c.even _ (step_src h)).1
    have b := from_start v ne .bob
    have q := from_start v ne .plain
    rw [p]
    unfold positive rem2 plain bob
    apply Bool.eq_iff_iff.mpr
    simp
    omega

theorem first_dst : dst (first x y t) = (dst t).filter (positive (winner x y)) := by
  simp only [dst,first,List.filter_map,Function.comp_def]

def copies (g : Bell → Bell) (u : Trail) : Trail :=
  u.flatMap fun z => [z,(rename g z.1,rename g z.2)]

theorem copies_src : src (copies g t) = twins (rename g) (src t) := by
  simp [src,copies,twins,List.map_flatMap,List.flatMap_map]

theorem copies_dst : dst (copies g t) = twins (rename g) (dst t) := by
  simp [dst,copies,twins,List.map_flatMap,List.flatMap_map]

theorem copies_even (t : Trail) : odd (copies g t).length = false := by
  induction t with
  | nil => rfl
  | cons a t ih =>
    change odd ((copies g t).length+1+1) = false
    rw [odd,odd,Bool.not_not,ih]

theorem Exchange.paired_src (e : Exchange g x y) (c : Cover t) (s : Stable g t) :
    (src (copies g (first x y t))).Perm (src t) := by
  rw [copies_src,first_src c e.pair]
  apply pairs_filter e.twice c.circuit.once s
  intro r hr
  unfold plain
  rw [next_rename]
  exact opposed (e.wins (next_valid (c.even _ hr).1 _))

theorem Exchange.paired_dst (e : Exchange g x y) (c : Cover t) (s : Stable g t) :
    (dst (copies g (first x y t))).Perm (dst t) := by
  rw [copies_dst,first_dst]
  have p := c.circuit.round
  have z (r : Row) : r ∈ dst t ↔ rename g r ∈ dst t :=
    p.mem_iff.symm.trans ((s r).trans p.mem_iff)
  exact pairs_filter e.twice (p.nodup c.circuit.once) z _
    (fun r hr => opposed (e.wins (c.even r (p.mem_iff.mpr hr)).1))

theorem Exchange.similar (e : Exchange g x y) (c : Cover t) (s : Stable g t) :
    Same (copies g (first x y t)) t := by
  have p := e.paired_src c s
  have q := e.paired_dst c s
  have m := matching_of_circuit c.circuit (fun _ h => (c.even _ h).1)
  refine ⟨⟨p.symm.nodup m.once,q.symm.nodup m.twice,fun a ha => m.valid a (p.mem_iff.mp ha),?_⟩,
    m,p,q⟩
  intro a b h
  obtain ⟨⟨r,u⟩,hu,z⟩ := List.mem_flatMap.mp h
  have step := m.step r u (List.mem_filter.mp hu).1
  simp only [List.mem_cons,List.not_mem_nil,or_false,Prod.mk.injEq] at z
  rcases z with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact step
  · rcases step with rfl|rfl
    · exact Or.inl (next_rename g r _).symm
    · exact Or.inr (next_rename g r _).symm
/-- The total comparison change on an arbitrary list of legal arrows.
No assumption is made on the order of these arrows. -/
theorem change_sum (ne : x ≠ y)
    (valid : ∀ r ∈ src t, Valid r)
    (legal : ∀ r s, (r,s) ∈ t → s = plain r ∨ s = bob r) :
    (total (winner x y) (dst t) - total (winner x y) (src t)) % 2 =
      total (stepValue (flips x y)) (src t) % 2 := by
  induction t with
  | nil => rfl
  | cons z t ih =>
    rcases z with ⟨r,s⟩
    have v := valid r List.mem_cons_self
    have h := ih (fun a ha => valid a (List.mem_cons_of_mem _ ha))
      (fun a b hb => legal a b (List.mem_cons_of_mem _ hb))
    have p : (winner x y s - winner x y r) % 2 = stepValue (flips x y) r % 2 := by
      rcases legal _ _ List.mem_cons_self with eq|eq
      · rw [eq]; exact from_start v ne .plain
      · rw [eq]; exact from_start v ne .bob
    change (winner x y s + total _ (dst t) - (winner x y r + total _ (src t))) % 2 =
      (stepValue (flips x y) r + total _ (src t)) % 2
    omega

theorem twice_total {l : List Row} {a : Increment} (h : Unchanged g a)
    (v : ∀ r ∈ l, Valid r) :
    total (stepValue a) (twins (rename g) l) = 2 * total (stepValue a) l := by
  induction l with
  | nil => rfl
  | cons r l ih =>
    have p := ih (fun s hs => v s (List.mem_cons_of_mem _ hs))
    rw [twins_cons,total,total,total,p,h r (v r List.mem_cons_self)]
    omega

/-- The flip count divided by two determines the block parity. -/
theorem Exchange.even (e : Exchange g x y) (c : Cover t) (s : Stable g t)
    (div : ∃ d : Int, total (stepValue (flips x y)) (src t) = 4*d) :
    blocks t = false := by
  have m := e.similar c s
  have p := m.start
  have q := m.stop
  rw [copies_src] at p
  rw [copies_dst] at q
  have perm := p.trans (c.circuit.round.trans q.symm)
  have nd := p.symm.nodup c.circuit.once
  have sign := twins_sign e.twice (winner x y) perm nd
    (fun a ha => e.wins (c.even a (p.mem_iff.mp ha)).1)
  have valid (a) (ha : a ∈ src (first x y t)) : Valid a := by
    obtain ⟨z,hz,rfl⟩ := List.mem_map.mp ha
    exact m.r.valid _ (List.mem_map.mpr ⟨z,(List.mem_filter.mp hz).1,rfl⟩)
  have d := change_sum e.pair valid
    (fun r u h => m.r.step _ _ (List.mem_filter.mp h).1)
  have twice := total_perm p (stepValue (flips x y))
  obtain ⟨a,ha⟩ := div
  rw [twice_total e.fixed valid,ha] at twice
  have eq : rem2 (total (winner x y) (src (first x y t))) =
      rem2 (total (winner x y) (dst (first x y t))) := by
    unfold rem2
    apply Bool.eq_iff_iff.mpr
    simp
    omega
  rw [← m.parity, blocks,copies_even,Bool.xor_false,bit,copies_src,copies_dst,sign,
    eq,Bool.xor_self]

theorem sum_starts (a : Increment) (r : Row) (w : List Six) :
    sumSteps a r w = total (stepValue a) (starts r w) := by
  induction w generalizing r with
  | nil => rfl
  | cons u w ih => rw [sumSteps,walk_cons,total,ih]

variable {k n : Nat} {xs : List Row}

theorem Collection.score (c : Collection k n t xs) (a : Increment) :
    total (Ringing.score a 1) xs = 3 * total (stepValue a) (src t) := by
  induction c with
  | empty => rfl
  | @add r w n t xs e _ _ _ _ ih =>
    rw [total_append,src_app,total_append,ih,rows_total a w e.1 e.2,
      sum_starts,starts]
    omega

theorem Collection.divisible (c : Collection k n t xs) (h : AllRows xs)
    (x y : Bell) : ∃ d : Int, total (stepValue (flips x y)) (src t) = 4*d := by
  have z := double_score h (flips x y) rounds
  have even : sign rounds = 1 := by decide
  rw [even,c.score] at z
  obtain ⟨d,hd⟩ := multiple_four h x y
  exact ⟨d,by omega⟩

theorem no_involution (c : Collection k n t xs) (h : AllRows xs)
    (hn : odd n = true) (invol : ∀ a, g (g a) = a) (moves : ∃ x, g x ≠ x) :
    ¬Stable g t := by
  intro s
  obtain ⟨x,hx⟩ := moves
  have e : Exchange g x (g x) := ⟨invol,rfl,Ne.symm hx⟩
  obtain ⟨p,q⟩ := c.count h.once
  have f := e.even (p.cover h) s (c.divisible h _ _)
  exact Bool.noConfusion (f.symm.trans (q.trans hn))

theorem no_involution_peal {r : Row} {w : List Six} (start : Even r)
    (erin : Erin w) (round : finish r w = r) (extent : AllRows (rows r w))
    (invol : ∀ a, g (g a) = a) (moves : ∃ x, g x ≠ x) : ¬Stable g (trail r w) :=
  no_involution (peal start erin round extent) extent rfl invol moves

#print axioms no_involution
end Ringing.Join
