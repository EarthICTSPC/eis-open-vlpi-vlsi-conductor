def addOne (n : Nat) : Nat := n + 1

theorem addOne_zero : addOne 0 = 1 := by
  rfl

theorem addOne_one : addOne 1 = 2 := by
  rfl
