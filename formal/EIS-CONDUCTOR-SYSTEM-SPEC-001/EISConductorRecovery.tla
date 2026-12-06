---------------- MODULE EISConductorRecovery ----------------
EXTENDS Naturals, FiniteSets

CONSTANTS Jobs, MaxActive, MaxQueued, MaxAttempts,
          CpuCapacity, CpuPerJob,
          PaidJobs, ApprovedPaidJobs, BudgetAuthorizedJobs,
          Operation, InputDigest, ApprovedOperation, ApprovedDigest

ASSUME Jobs # {}
ASSUME MaxActive \in Nat
ASSUME MaxQueued \in Nat
ASSUME MaxAttempts \in Nat
ASSUME CpuCapacity \in Nat
ASSUME CpuPerJob \in Nat
ASSUME PaidJobs \subseteq Jobs
ASSUME ApprovedPaidJobs \subseteq Jobs
ASSUME BudgetAuthorizedJobs \subseteq Jobs
ASSUME Operation \in STRING
ASSUME InputDigest \in STRING
ASSUME ApprovedOperation \in STRING
ASSUME ApprovedDigest \in STRING

Statuses == {"NEW", "QUEUED", "RUNNING", "RETRY_WAIT",
             "SUCCEEDED", "FAILED", "CANCELLED"}
Terminal == {"SUCCEEDED", "FAILED", "CANCELLED"}

VARIABLES status, queued, active, attempts, committed,
          deliveryCount, reservedCpu
vars == <<status, queued, active, attempts, committed,
          deliveryCount, reservedCpu>>

Init ==
  /\ status = [j \in Jobs |-> "NEW"]
  /\ queued = {}
  /\ active = {}
  /\ attempts = [j \in Jobs |-> 0]
  /\ committed = {}
  /\ deliveryCount = [j \in Jobs |-> 0]
  /\ reservedCpu = 0

PaidGate(j) ==
  j \notin PaidJobs \/
    (j \in ApprovedPaidJobs
     /\ j \in BudgetAuthorizedJobs
     /\ Operation = ApprovedOperation
     /\ InputDigest = ApprovedDigest)

Submit(j) ==
  /\ j \in Jobs
  /\ status[j] = "NEW"
  /\ Cardinality(queued) < MaxQueued
  /\ status' = [status EXCEPT ![j] = "QUEUED"]
  /\ queued' = queued \cup {j}
  /\ UNCHANGED <<active, attempts, committed, deliveryCount, reservedCpu>>

Dispatch(j) ==
  /\ j \in queued
  /\ PaidGate(j)
  /\ Cardinality(active) < MaxActive
  /\ reservedCpu + CpuPerJob <= CpuCapacity
  /\ status' = [status EXCEPT ![j] = "RUNNING"]
  /\ queued' = queued \ {j}
  /\ active' = active \cup {j}
  /\ reservedCpu' = reservedCpu + CpuPerJob
  /\ UNCHANGED <<attempts, committed, deliveryCount>>

WorkerLost(j) ==
  /\ j \in active
  /\ active' = active \ {j}
  /\ reservedCpu' = reservedCpu - CpuPerJob
  /\ attempts' = [attempts EXCEPT ![j] = @ + 1]
  /\ IF attempts[j] + 1 < MaxAttempts
        THEN status' = [status EXCEPT ![j] = "RETRY_WAIT"]
        ELSE status' = [status EXCEPT ![j] = "FAILED"]
  /\ UNCHANGED <<queued, committed, deliveryCount>>

RequeueRetry(j) ==
  /\ status[j] = "RETRY_WAIT"
  /\ Cardinality(queued) < MaxQueued
  /\ status' = [status EXCEPT ![j] = "QUEUED"]
  /\ queued' = queued \cup {j}
  /\ UNCHANGED <<active, attempts, committed, deliveryCount, reservedCpu>>

Complete(j) ==
  /\ j \in active
  /\ j \notin committed
  /\ status' = [status EXCEPT ![j] = "SUCCEEDED"]
  /\ active' = active \ {j}
  /\ committed' = committed \cup {j}
  /\ deliveryCount' = [deliveryCount EXCEPT ![j] = @ + 1]
  /\ reservedCpu' = reservedCpu - CpuPerJob
  /\ UNCHANGED <<queued, attempts>>

DuplicateDelivery(j) ==
  /\ j \in committed
  /\ deliveryCount[j] < 2
  /\ deliveryCount' = [deliveryCount EXCEPT ![j] = @ + 1]
  /\ UNCHANGED <<status, queued, active, attempts, committed, reservedCpu>>

CancelQueued(j) ==
  /\ j \in queued
  /\ status' = [status EXCEPT ![j] = "CANCELLED"]
  /\ queued' = queued \ {j}
  /\ UNCHANGED <<active, attempts, committed, deliveryCount, reservedCpu>>

CancelRunning(j) ==
  /\ j \in active
  /\ status' = [status EXCEPT ![j] = "CANCELLED"]
  /\ active' = active \ {j}
  /\ reservedCpu' = reservedCpu - CpuPerJob
  /\ UNCHANGED <<queued, attempts, committed, deliveryCount>>

NoOp == UNCHANGED vars

Next ==
  \/ \E j \in Jobs : Submit(j)
  \/ \E j \in Jobs : Dispatch(j)
  \/ \E j \in Jobs : WorkerLost(j)
  \/ \E j \in Jobs : RequeueRetry(j)
  \/ \E j \in Jobs : Complete(j)
  \/ \E j \in Jobs : DuplicateDelivery(j)
  \/ \E j \in Jobs : CancelQueued(j)
  \/ \E j \in Jobs : CancelRunning(j)
  \/ NoOp

TypeOK ==
  /\ status \in [Jobs -> Statuses]
  /\ queued \subseteq Jobs
  /\ active \subseteq Jobs
  /\ queued \cap active = {}
  /\ attempts \in [Jobs -> 0..MaxAttempts]
  /\ committed \subseteq Jobs
  /\ deliveryCount \in [Jobs -> 0..2]
  /\ reservedCpu \in Nat

AdmissionBound == Cardinality(queued) <= MaxQueued
ConcurrencyBound == Cardinality(active) <= MaxActive
ResourceBound == reservedCpu <= CpuCapacity
ReservationAccounting == reservedCpu = Cardinality(active) * CpuPerJob
QueueStatusConsistency == \A j \in queued : status[j] = "QUEUED"
ActiveStatusConsistency == \A j \in active : status[j] = "RUNNING"
CommitConsistency ==
  /\ \A j \in committed : status[j] = "SUCCEEDED"
  /\ \A j \in Jobs : status[j] = "SUCCEEDED" <=> j \in committed
NoTerminalWork ==
  \A j \in Jobs : status[j] \in Terminal =>
    (j \notin queued /\ j \notin active)
SingleLogicalCommit ==
  \A j \in Jobs : j \in committed => deliveryCount[j] >= 1
PaidExecutionAuthorized ==
  \A j \in active : j \in PaidJobs => PaidGate(j)

Spec == Init /\ [][Next]_vars

THEOREM Spec => []TypeOK
THEOREM Spec => []AdmissionBound
THEOREM Spec => []ConcurrencyBound
THEOREM Spec => []ResourceBound
THEOREM Spec => []ReservationAccounting
THEOREM Spec => []QueueStatusConsistency
THEOREM Spec => []ActiveStatusConsistency
THEOREM Spec => []CommitConsistency
THEOREM Spec => []NoTerminalWork
THEOREM Spec => []SingleLogicalCommit
THEOREM Spec => []PaidExecutionAuthorized

=================================================
