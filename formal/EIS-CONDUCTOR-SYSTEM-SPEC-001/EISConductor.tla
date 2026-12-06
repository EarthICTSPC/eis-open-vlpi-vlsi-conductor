---------------- MODULE EISConductor ----------------
EXTENDS Naturals, FiniteSets

CONSTANTS Jobs, MaxActive, MaxQueued, PaidJobs, AuthorizedPaid, BudgetOK
ASSUME Jobs # {}
ASSUME MaxActive \in Nat
ASSUME MaxQueued \in Nat
ASSUME AuthorizedPaid \subseteq Jobs
ASSUME BudgetOK \subseteq Jobs

Statuses == {"NEW", "QUEUED", "RUNNING", "SUCCEEDED", "FAILED", "CANCELLED"}
Terminal == {"SUCCEEDED", "FAILED", "CANCELLED"}

VARIABLES status, queued, active, committed
vars == <<status, queued, active, committed>>

Init ==
  /\ status = [j \in Jobs |-> "NEW"]
  /\ queued = {}
  /\ active = {}
  /\ committed = {}

Submit(j) ==
  /\ j \in Jobs
  /\ status[j] = "NEW"
  /\ Cardinality(queued) < MaxQueued
  /\ (j \notin PaidJobs \/ (j \in AuthorizedPaid /\ j \in BudgetOK))
  /\ status' = [status EXCEPT ![j] = "QUEUED"]
  /\ queued' = queued \cup {j}
  /\ UNCHANGED <<active, committed>>

Dispatch(j) ==
  /\ j \in queued
  /\ Cardinality(active) < MaxActive
  /\ status' = [status EXCEPT ![j] = "RUNNING"]
  /\ queued' = queued \ {j}
  /\ active' = active \cup {j}
  /\ UNCHANGED committed

Complete(j) ==
  /\ j \in active
  /\ status' = [status EXCEPT ![j] = "SUCCEEDED"]
  /\ active' = active \ {j}
  /\ committed' = committed \cup {j}
  /\ UNCHANGED queued

CancelQueued(j) ==
  /\ j \in queued
  /\ status' = [status EXCEPT ![j] = "CANCELLED"]
  /\ queued' = queued \ {j}
  /\ UNCHANGED <<active, committed>>

CancelRunning(j) ==
  /\ j \in active
  /\ status' = [status EXCEPT ![j] = "CANCELLED"]
  /\ active' = active \ {j}
  /\ UNCHANGED <<queued, committed>>

Next ==
  \/ \E j \in Jobs : Submit(j)
  \/ \E j \in Jobs : Dispatch(j)
  \/ \E j \in Jobs : Complete(j)
  \/ \E j \in Jobs : CancelQueued(j)
  \/ \E j \in Jobs : CancelRunning(j)

TypeOK ==
  /\ status \in [Jobs -> Statuses]
  /\ queued \subseteq Jobs
  /\ active \subseteq Jobs
  /\ queued \cap active = {}
  /\ committed \subseteq Jobs

BoundedAdmission ==
  Cardinality(queued) <= MaxQueued

BoundedConcurrency ==
  Cardinality(active) <= MaxActive

StateConsistency ==
  /\ \A j \in queued : status[j] = "QUEUED"
  /\ \A j \in active : status[j] = "RUNNING"
  /\ \A j \in committed : status[j] = "SUCCEEDED"

TerminalStatesDoNotReenter ==
  \A j \in Jobs : status[j] \in Terminal => status'[j] = status[j]

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []BoundedAdmission
THEOREM Spec => []BoundedConcurrency
THEOREM Spec => []StateConsistency

=================================================
