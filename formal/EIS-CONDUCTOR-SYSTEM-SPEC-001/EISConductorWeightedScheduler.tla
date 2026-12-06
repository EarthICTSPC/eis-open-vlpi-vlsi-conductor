---------------- MODULE EISConductorWeightedScheduler ----------------
EXTENDS Naturals, FiniteSets

CONSTANTS TenantAJobs, TenantBJobs,
          MaxGlobalActive, MaxGlobalQueued,
          MaxQueuedPerTenant, WeightA, WeightB

Jobs == TenantAJobs \cup TenantBJobs
Tenants == {"A", "B"}
ASSUME TenantAJobs # {}
ASSUME TenantBJobs # {}
ASSUME TenantAJobs \cap TenantBJobs = {}
ASSUME MaxGlobalActive \in Nat
ASSUME MaxGlobalQueued \in Nat
ASSUME MaxQueuedPerTenant \in Nat
ASSUME WeightA \in Nat \ {0}
ASSUME WeightB \in Nat \ {0}

VARIABLES status, queued, active, turn, credit
vars == <<status, queued, active, turn, credit>>

Statuses == {"NEW", "QUEUED", "RUNNING", "DONE"}
TenantJobs(t) == IF t = "A" THEN TenantAJobs ELSE TenantBJobs
QueuedFor(t) == queued \cap TenantJobs(t)

CanDispatchA ==
  /\ QueuedFor("A") # {}
  /\ credit["A"] > 0
  /\ Cardinality(active) < MaxGlobalActive

CanDispatchB ==
  /\ QueuedFor("B") # {}
  /\ credit["B"] > 0
  /\ Cardinality(active) < MaxGlobalActive

Init ==
  /\ status = [j \in Jobs |-> "NEW"]
  /\ queued = {}
  /\ active = {}
  /\ turn = "A"
  /\ credit = [t \in Tenants |-> IF t = "A" THEN WeightA ELSE WeightB]

Submit(j) ==
  /\ j \in Jobs
  /\ status[j] = "NEW"
  /\ Cardinality(queued) < MaxGlobalQueued
  /\ Cardinality(QueuedFor(IF j \in TenantAJobs THEN "A" ELSE "B")) < MaxQueuedPerTenant
  /\ status' = [status EXCEPT ![j] = "QUEUED"]
  /\ queued' = queued \cup {j}
  /\ UNCHANGED <<active, turn, credit>>

DispatchA ==
  /\ turn = "A"
  /\ CanDispatchA
  /\ \E j \in QueuedFor("A") :
       /\ status' = [status EXCEPT ![j] = "RUNNING"]
       /\ queued' = queued \ {j}
       /\ active' = active \cup {j}
  /\ credit' = [credit EXCEPT !["A"] = @ - 1]
  /\ turn' = "B"

DispatchB ==
  /\ turn = "B"
  /\ CanDispatchB
  /\ \E j \in QueuedFor("B") :
       /\ status' = [status EXCEPT ![j] = "RUNNING"]
       /\ queued' = queued \ {j}
       /\ active' = active \cup {j}
  /\ credit' = [credit EXCEPT !["B"] = @ - 1]
  /\ turn' = "A"

AdvanceA ==
  /\ turn = "A"
  /\ ~CanDispatchA
  /\ turn' = "B"
  /\ UNCHANGED <<status, queued, active, credit>>

AdvanceB ==
  /\ turn = "B"
  /\ ~CanDispatchB
  /\ turn' = "A"
  /\ UNCHANGED <<status, queued, active, credit>>

Refill ==
  /\ queued # {}
  /\ Cardinality(active) < MaxGlobalActive
  /\ ~CanDispatchA
  /\ ~CanDispatchB
  /\ credit' = [t \in Tenants |-> IF t = "A" THEN WeightA ELSE WeightB]
  /\ turn' = "A"
  /\ UNCHANGED <<status, queued, active>>

Complete(j) ==
  /\ j \in active
  /\ status' = [status EXCEPT ![j] = "DONE"]
  /\ active' = active \ {j}
  /\ UNCHANGED <<queued, turn, credit>>

CompleteAny == \E j \in Jobs : Complete(j)

Next ==
  \/ \E j \in Jobs : Submit(j)
  \/ DispatchA
  \/ DispatchB
  \/ AdvanceA
  \/ AdvanceB
  \/ Refill
  \/ CompleteAny

TypeOK ==
  /\ status \in [Jobs -> Statuses]
  /\ queued \subseteq Jobs
  /\ active \subseteq Jobs
  /\ queued \cap active = {}
  /\ turn \in Tenants
  /\ credit \in [Tenants -> Nat]

QueueStatusConsistency ==
  \A j \in queued : status[j] = "QUEUED"

ActiveStatusConsistency ==
  \A j \in active : status[j] = "RUNNING"

GlobalActiveBound == Cardinality(active) <= MaxGlobalActive
GlobalQueueBound == Cardinality(queued) <= MaxGlobalQueued

TenantQueueBound ==
  /\ Cardinality(QueuedFor("A")) <= MaxQueuedPerTenant
  /\ Cardinality(QueuedFor("B")) <= MaxQueuedPerTenant

NoDuplicateMembership ==
  queued \cap active = {}

CreditBound ==
  /\ credit["A"] <= WeightA
  /\ credit["B"] <= WeightB

Spec ==
  Init /\ [][Next]_vars
  /\ WF_vars(DispatchA)
  /\ WF_vars(DispatchB)
  /\ WF_vars(AdvanceA)
  /\ WF_vars(AdvanceB)
  /\ WF_vars(Refill)
  /\ WF_vars(CompleteAny)

TenantAProgress ==
  \A j \in TenantAJobs :
    []( (j \in queued) => <> (status[j] = "RUNNING" \/ status[j] = "DONE") )

TenantBProgress ==
  \A j \in TenantBJobs :
    []( (j \in queued) => <> (status[j] = "RUNNING" \/ status[j] = "DONE") )

THEOREM Spec => []TypeOK
THEOREM Spec => []QueueStatusConsistency
THEOREM Spec => []ActiveStatusConsistency
THEOREM Spec => []GlobalActiveBound
THEOREM Spec => []GlobalQueueBound
THEOREM Spec => []TenantQueueBound
THEOREM Spec => []CreditBound
THEOREM Spec => TenantAProgress
THEOREM Spec => TenantBProgress
====
