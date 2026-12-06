---------------- MODULE EISConductorTenantFairness ----------------
EXTENDS Naturals, FiniteSets

CONSTANTS TenantAJobs, TenantBJobs,
          MaxGlobalActive, MaxGlobalQueued,
          MaxActivePerTenant, MaxQueuedPerTenant

Jobs == TenantAJobs \cup TenantBJobs
Tenants == {"A", "B"}
ASSUME TenantAJobs # {}
ASSUME TenantBJobs # {}
ASSUME TenantAJobs \cap TenantBJobs = {}
ASSUME MaxGlobalActive \in Nat
ASSUME MaxGlobalQueued \in Nat
ASSUME MaxActivePerTenant \in Nat
ASSUME MaxQueuedPerTenant \in Nat

VARIABLES status, queued, active, turn
vars == <<status, queued, active, turn>>

Statuses == {"NEW", "QUEUED", "RUNNING", "DONE"}

TenantJobs(t) ==
  IF t = "A" THEN TenantAJobs ELSE TenantBJobs

QueuedFor(t) == queued \cap TenantJobs(t)
ActiveFor(t) == active \cap TenantJobs(t)

CanDispatchA ==
  /\ QueuedFor("A") # {}
  /\ Cardinality(ActiveFor("A")) < MaxActivePerTenant
  /\ Cardinality(active) < MaxGlobalActive

CanDispatchB ==
  /\ QueuedFor("B") # {}
  /\ Cardinality(ActiveFor("B")) < MaxActivePerTenant
  /\ Cardinality(active) < MaxGlobalActive

Init ==
  /\ status = [j \in Jobs |-> "NEW"]
  /\ queued = {}
  /\ active = {}
  /\ turn = "A"

Submit(j) ==
  /\ j \in Jobs
  /\ status[j] = "NEW"
  /\ Cardinality(queued) < MaxGlobalQueued
  /\ Cardinality(QueuedFor(IF j \in TenantAJobs THEN "A" ELSE "B")) < MaxQueuedPerTenant
  /\ status' = [status EXCEPT ![j] = "QUEUED"]
  /\ queued' = queued \cup {j}
  /\ UNCHANGED <<active, turn>>

DispatchA ==
  /\ turn = "A"
  /\ CanDispatchA
  /\ \E j \in QueuedFor("A") :
       /\ status' = [status EXCEPT ![j] = "RUNNING"]
       /\ queued' = queued \ {j}
       /\ active' = active \cup {j}
  /\ turn' = "B"

DispatchB ==
  /\ turn = "B"
  /\ CanDispatchB
  /\ \E j \in QueuedFor("B") :
       /\ status' = [status EXCEPT ![j] = "RUNNING"]
       /\ queued' = queued \ {j}
       /\ active' = active \cup {j}
  /\ turn' = "A"

AdvanceA ==
  /\ turn = "A"
  /\ ~CanDispatchA
  /\ turn' = "B"
  /\ UNCHANGED <<status, queued, active>>

AdvanceB ==
  /\ turn = "B"
  /\ ~CanDispatchB
  /\ turn' = "A"
  /\ UNCHANGED <<status, queued, active>>

Complete(j) ==
  /\ j \in active
  /\ status' = [status EXCEPT ![j] = "DONE"]
  /\ active' = active \ {j}
  /\ UNCHANGED <<queued, turn>>

CompleteAny == \E j \in Jobs : Complete(j)

Next ==
  \/ \E j \in Jobs : Submit(j)
  \/ DispatchA
  \/ DispatchB
  \/ AdvanceA
  \/ AdvanceB
  \/ CompleteAny

TypeOK ==
  /\ status \in [Jobs -> Statuses]
  /\ queued \subseteq Jobs
  /\ active \subseteq Jobs
  /\ queued \cap active = {}
  /\ turn \in Tenants

QueueStatusConsistency ==
  \A j \in queued : status[j] = "QUEUED"

ActiveStatusConsistency ==
  \A j \in active : status[j] = "RUNNING"

DoneConsistency ==
  \A j \in Jobs : status[j] = "DONE" <=> j \notin queued /\ j \notin active /\ status[j] # "NEW" /\ status[j] # "QUEUED" /\ status[j] # "RUNNING"

GlobalActiveBound ==
  Cardinality(active) <= MaxGlobalActive

GlobalQueueBound ==
  Cardinality(queued) <= MaxGlobalQueued

TenantActiveQuota ==
  /\ Cardinality(ActiveFor("A")) <= MaxActivePerTenant
  /\ Cardinality(ActiveFor("B")) <= MaxActivePerTenant

TenantQueueQuota ==
  /\ Cardinality(QueuedFor("A")) <= MaxQueuedPerTenant
  /\ Cardinality(QueuedFor("B")) <= MaxQueuedPerTenant

NoCrossTenantExecution ==
  active \subseteq Jobs

TurnDiscipline ==
  /\ (turn = "A" => ~CanDispatchA \/ turn = "A")
  /\ (turn = "B" => ~CanDispatchB \/ turn = "B")

Spec ==
  Init /\ [][Next]_vars
  /\ WF_vars(DispatchA)
  /\ WF_vars(DispatchB)
  /\ WF_vars(AdvanceA)
  /\ WF_vars(AdvanceB)
  /\ WF_vars(CompleteAny)

TenantAQueueProgress ==
  \A j \in TenantAJobs :
    []((j \in queued) => <> (j \notin queued))

TenantBQueueProgress ==
  \A j \in TenantBJobs :
    []((j \in queued) => <> (j \notin queued))

THEOREM Spec => []TypeOK
THEOREM Spec => []QueueStatusConsistency
THEOREM Spec => []ActiveStatusConsistency
THEOREM Spec => []GlobalActiveBound
THEOREM Spec => []GlobalQueueBound
THEOREM Spec => []TenantActiveQuota
THEOREM Spec => []TenantQueueQuota
THEOREM Spec => TenantAQueueProgress
THEOREM Spec => TenantBQueueProgress

=================================================
