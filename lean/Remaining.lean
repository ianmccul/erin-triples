import Conclusion

/-!
What remains of the exact-parts question after the two hand proofs?
A nontrivial repeat must be a three-part with two disjoint 3-cycles
as part end. This reduction does not assert the search result for
that last case.
-/
namespace Ringing

theorem power_add (g : Bell → Bell) (i j : Nat) (a : Bell) :
    power g (i+j) a = power g i (power g j a) := by
  induction i with
  | zero => simp [power]
  | succ i ih => simp only [Nat.succ_add, power, ih]

theorem power_period {g : Bell → Bell} {a : Bell} {p : Nat}
    (hp : power g p a = a) (i : Nat) : power g (i*p) a = a := by
  induction i with
  | zero => simp [power]
  | succ i ih => rw [Nat.succ_mul, power_add, hp, ih]

theorem short_orbit {g : Bell → Bell} (inj : Function.Injective g) (a : Bell) :
    ∃ k, 0 < k ∧ k ≤ 7 ∧ power g k a = a := by
  have cancel (i : Nat) : Function.Injective (power g i) := by
    induction i with
    | zero => exact fun _ _ h => h
    | succ i ih => exact fun _ _ h => ih (inj h)
  apply Classical.byContradiction
  intro none
  let l := (List.range 8).map fun i => power g i a
  have distinct : l.Nodup := by
    apply List.pairwise_map.mpr
    apply List.Pairwise.imp_of_mem _ List.pairwise_lt_range
    intro i j hi hj lt equal
    have lim := List.mem_range.mp hj
    apply none
    refine ⟨j-i, by omega, by omega, cancel i ?_⟩
    rw [← power_add, Nat.add_sub_of_le (Nat.le_of_lt lt)]
    exact equal.symm
  have sub : l ⊆ rounds.entries := fun {x} _ => complete x
  have len := distinct.length_le_of_subset sub
  exact (by decide : ¬8 ≤ 7) len

/-- Repetition by n parts is already known to exclude 2, 5 and 7
as factors. Each bell has a period of at most seven, so only one
and three remain as possible least periods. -/
theorem cube_returns {g : Bell → Bell} {n : Nat} {a : Bell}
    (factors : ¬ (2 ∣ n ∨ 5 ∣ n ∨ 7 ∣ n))
    (period : power g n a = a) (k : Nat) (small : 0 < k ∧ k ≤ 7)
    (step : power g k a = a) : power g 3 a = a := by
  induction k using Nat.strongRecOn with
  | ind k ih =>
    by_cases div : k ∣ n
    · have choices : k = 1 ∨ k = 3 := by
        have poss : k = 1 ∨ k = 2 ∨ k = 3 ∨ k = 4 ∨ k = 5 ∨ k = 6 ∨ k = 7 := by omega
        rcases poss with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> omega
      rcases choices with rfl | rfl
      · exact power_period step 3
      · exact step
    · have nz : n % k ≠ 0 := fun he => div (Nat.dvd_of_mod_eq_zero he)
      have lt := Nat.mod_lt n small.1
      apply ih (n % k) lt (by omega)
      rw [← Nat.mod_add_div n k, Nat.mul_comm k (n/k), power_add, power_period step] at period
      exact period

theorem possible_number (n : Nat) (r : Row) (w : List Six)
    (hn : 1 < n) (slow : Erin w) (ex : RepeatedExtent n r w) : n = 3 := by
  have factors : ¬ (2 ∣ n ∨ 5 ∣ n ∨ 7 ∣ n) :=
    fun h => noErinFactors _ _ _ slow h ex
  obtain ⟨g,e⟩ := ex.part
  have inj : Function.Injective g := by
    intro a b equal
    have h := e.period a
    have k := e.period b
    have rep (z : Bell) : power g n z = power g (n-1) (g z) := by
      change power g n z = power g (n-1) (power g 1 z)
      rw [← power_add, Nat.sub_add_cancel (by omega)]
    rw [rep, equal, ← rep, k] at h
    exact h.symm
  have ret : finish r (repeatPart w 3) = r := by
    rw [finish_power e.endPart]
    apply row_ext
    intro i
    rw [bell_rename]
    obtain ⟨k, pos, lim, step⟩ := short_orbit inj (bell r i)
    exact cube_returns factors (e.period _) k ⟨pos,lim⟩ step
  apply Classical.byContradiction
  intro bad
  have ge : 4 ≤ n := by omega
  obtain ⟨m,h⟩ : ∃ m, n = m+1+3 := ⟨n-4, by omega⟩
  have split : repeatPart w n = repeatPart w 3 ++ repeatPart w (m+1) := by
    rw [h]
    simp only [repeatPart, List.append_nil, List.append_assoc]
  have all := e.extent
  have once := all.once
  rw [split, rows_append, ret] at once
  cases w with
  | nil =>
    have empty : ∀ i, repeatPart [] i = [] := by
      intro i; induction i <;> simp_all [repeatPart]
    have mem := (all.full r).mpr ex.start
    simp [empty, rows] at mem
  | cons s w =>
    have first (q : Nat) : r ∈ rows r (repeatPart (s::w) (q+1)) := by
      rw [repeatPart]
      simp [rows, sixRows]
    exact (List.nodup_append.mp once).2.2 r (first 2) r (first m) rfl

def rotateFront (t : Row) : Row := ⟨t.b,t.c,t.a,t.d,t.e,t.f,t.g⟩

/-- No matter where we find a row within a six, turning its front
three produces another row in that same six. -/
theorem rotate_six (r : Row) (s : Six) (t : Row) (h : t ∈ sixRows r s) :
    rotateFront t ∈ sixRows r s := by
  rcases s with ⟨k,c⟩
  simp only [sixRows, List.mem_cons, List.not_mem_nil, or_false] at h ⊢
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl <;> cases k <;>
    first | exact Or.inl rfl | exact Or.inr (Or.inl rfl) |
      exact Or.inr (Or.inr (Or.inl rfl)) |
      exact Or.inr (Or.inr (Or.inr (Or.inl rfl))) |
      exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inl rfl)))) |
      exact Or.inr (Or.inr (Or.inr (Or.inr (Or.inr rfl))))

theorem rotate_part (r : Row) (w : List Six) (t : Row) (h : t ∈ rows r w) :
    rotateFront t ∈ rows r w := by
  induction w generalizing r with
  | nil => simp [rows] at h
  | cons s w ih =>
    rw [rows, List.mem_append] at h ⊢
    exact h.imp (rotate_six r s t) (ih _)

theorem rows_rename (g : Bell → Bell) (r : Row) (w : List Six) :
    rows (rename g r) w = (rows r w).map (rename g) := by
  induction w generalizing r with
  | nil => rfl
  | cons s w ih =>
    rw [rows, rows, next_rename, ih, List.map_append]
    rcases s with ⟨k,c⟩
    cases k <;> rfl

theorem no_fixed_six {r : Row} {g : Bell → Bell} {w : List Six}
    (ex : Exact 3 g r w) (t : Row) (v : Valid t) :
    rename g t ≠ rotateFront t := by
  intro eq
  have mem := (ex.extent.full t).mpr v
  have once := ex.extent.once
  have div : rows r (repeatPart w 3) =
      rows r w ++ (rows (rename g r) w ++ rows (rename g (rename g r)) w) := by
    rw [repeatPart, repeatPart, repeatPart, repeatPart, List.append_nil, rows_append,
        ex.endPart, rows_append, finish_rename, ex.endPart]
  rw [div, List.mem_append, List.mem_append] at mem
  rw [div] at once
  have first := (List.nodup_append.mp once).2.2
  have second := (List.nodup_append.mp (List.nodup_append.mp once).2.1).2.2
  have next (a : Row) (m : t ∈ rows a w) : rotateFront t ∈ rows (rename g a) w := by
    rw [rows_rename]
    exact List.mem_map.mpr ⟨t,m,eq⟩
  rcases mem with m | m | m
  · exact first _ (rotate_part _ _ t m) _ (List.mem_append.mpr (Or.inl (next _ m))) rfl
  · exact second _ (rotate_part _ _ t m) _ (next _ m) rfl
  · have back : rename g (rename g (rename g r)) = r := by
      apply row_ext
      intro i
      rw [bell_rename, bell_rename, bell_rename]
      exact ex.period _
    have h := next _ m
    rw [back] at h
    exact first _ h _ (List.mem_append.mpr (Or.inr (rotate_part _ _ t m))) rfl


/-- t names the two cycles in order, with the fixed bell last. -/
def DoubleThree (g : Bell → Bell) : Prop :=
  ∃ t, Valid t ∧ rename g t = ⟨t.b,t.c,t.a,t.e,t.f,t.d,t.g⟩

theorem double_cycle {r : Row} {g : Bell → Bell} {w : List Six}
    (ex : Exact 3 g r w) : DoubleThree g := by
  have ord : ∀ a, g (g (g a)) = a := ex.period
  obtain ⟨a,ha⟩ := ex.moves
  let b := g a
  let c := g b
  have ab : g a = b := rfl
  have bc : g b = c := rfl
  have ca : g c = a := ord a
  have three : [a,b,c].Nodup := by simp; grind
  have other : ∃ d, d ∉ [a,b,c] ∧ g d ≠ d := by
    apply Classical.byContradiction
    intro none
    have fixed (x : Bell) (hx : x ∉ [a,b,c]) : g x = x := by
      apply Classical.byContradiction
      exact fun h => none ⟨x,hx,h⟩
    obtain ⟨p,hp⟩ := spare (l := [a,b,c]) (by simp)
    obtain ⟨q,hq⟩ := spare (l := [p,a,b,c]) (by simp)
    obtain ⟨s,hs⟩ := spare (l := [q,p,a,b,c]) (by simp)
    obtain ⟨u,hu⟩ := spare (l := [s,q,p,a,b,c]) (by simp)
    have v : Valid ⟨a,b,c,p,q,s,u⟩ := by
      simp [Valid, Row.entries] at hp hq hs hu three ⊢
      grind
    apply no_fixed_six ex _ v
    have fp := fixed p hp
    have fq := fixed q (by simp at hq ⊢; grind)
    have fs := fixed s (by simp at hs ⊢; grind)
    have fu := fixed u (by simp at hu ⊢; grind)
    simp only [rename, rotateFront, ab, bc, ca, fp, fq, fs, fu]
  obtain ⟨d,hd,move⟩ := other
  let e := g d
  let f := g e
  have de : g d = e := rfl
  have ef : g e = f := rfl
  have fd : g f = d := ord d
  have six : [a,b,c,d,e,f].Nodup := by
    simp at three hd ⊢
    grind
  obtain ⟨x,hx⟩ := spare (l := [a,b,c,d,e,f]) (by simp)
  let t : Row := ⟨a,b,c,d,e,f,x⟩
  have v : Valid t := by
    simp [Valid, t, Row.entries] at six hx ⊢
    grind
  have fix : g x = x := by
    have m := valid_mem v (g x)
    have ox := ord x
    simp [t, Row.entries] at hx m
    grind
  exact ⟨t,v,by simp only [t, rename, ab, bc, ca, de, ef, fd, fix]⟩

theorem remaining_case (n : Nat) (r : Row) (w : List Six) (hn : 1 < n)
    (slow : Erin w) (ex : RepeatedExtent n r w) :
    n = 3 ∧ ∃ g, Exact 3 g r w ∧ DoubleThree g := by
  obtain rfl := possible_number n r w hn slow ex
  obtain ⟨g,h⟩ := ex.part
  exact ⟨rfl,g,h,double_cycle h⟩


/-- Numbering bells from zero, this is (123)(456) in ringing notation. -/
def standard3 := bell ⟨1,2,0,4,5,3,6⟩

theorem valid_relabel {s : Row} (v : Valid s) {p : Bell → Bell}
    (inj : Function.Injective p) : Valid (rename p s) := by
  have eq : (rename p s).entries = s.entries.map p := rfl
  rw [Valid, eq]
  apply List.pairwise_map.mpr
  exact List.Pairwise.imp (fun ne h => ne (inj h)) v

theorem relabel_extent {l : List Row} (e : AllRows l) {t : Row} (v : Valid t) :
    AllRows (l.map (rename (pos t))) := by
  have inj : Function.Injective (bell t) := by
    intro i j eq
    rw [← pos_bell v i, ← pos_bell v j, eq]
  have back (s : Row) : rename (bell t) (rename (pos t) s) = s := by
    simp only [rename, bell_pos v]
  constructor
  · apply List.pairwise_map.mpr
    apply List.Pairwise.imp _ e.once
    intro a b ne eq
    have same := congrArg (rename (bell t)) eq
    rw [back, back] at same
    exact ne same
  · intro r
    rw [List.mem_map]
    constructor
    · rintro ⟨a,ha,rfl⟩
      exact valid_relabel ((e.full a).mp ha) (pos_injective v)
    · intro h
      exact ⟨rename (bell t) r, (e.full _).mpr (valid_relabel h inj),
        by simp only [rename, pos_bell v]⟩

/-- The only search required uses one specified permutation of labels.
An arbitrary first row must be allowed. -/
theorem standard_case (n : Nat) (r : Row) (w : List Six) (hn : 1 < n)
    (slow : Erin w) (ex : RepeatedExtent n r w) :
    n = 3 ∧ ∃ u, Exact 3 standard3 u w := by
  obtain ⟨hn3,g,h,t,v,step⟩ := remaining_case n r w hn slow ex
  have shift (b : Bell) : pos t (g b) = standard3 (pos t b) := by
    have s : ∀ i, g (bell t i) = bell t (standard3 i) := by
      intro i
      rw [← bell_rename t g i, step]
      rcases cases7 i with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> rfl
    have k := s (pos t b)
    rw [bell_pos v] at k
    rw [k, pos_bell v]
  refine ⟨hn3, rename (pos t) r, valid_relabel h.start (pos_injective v), ?_, ?_, ?_⟩
  · rw [finish_rename, h.endPart]
    simp only [rename, shift]
  · rw [finish_rename, h.round]
  · rw [rows_rename]
    exact relabel_extent h.extent v

#print axioms remaining_case
#print axioms standard_case
end Ringing
