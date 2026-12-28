# Implementation and completion

Implement the approved scope and respect local instructions. Meanwhile keep in `implementation.md` ([template](../assets/templates/implementation.md)) only what reliable continuation needs: done, remaining, blockers, references.

When new input or a discovery affects the approved plan, assess impact and record material deviations with their decisions ([approval.md](approval.md)). Continue independent authorized work; never silently guess a consequential choice.

Before reporting readiness for acceptance, `implementation.md` MUST state:

- delivered behavior and affected repositories;
- approved plan revisions followed;
- result per acceptance ID (`AC1`): `Passed`, `Failed`, `Not run` or `Blocked`, with evidence and limitations;
- material deviations and decision references;
- remaining work, unresolved issues and unverified behavior;
- commits, branches or PRs, and merge and deployment state where applicable.

Written code is not verification. Keep missing test access or integration environments visible. Run checks proportionate to the change, plus required repository checks.

Distinguish implemented, verified, merged, deployed and accepted: local work can be ready for acceptance undeployed if the approved scope allows. A partial delivery is not `Complete` unless the user explicitly accepts a revised scope and the record reflects it.

Before `Complete`, every deferred finding and remaining item MUST become a new change or be dropped by a recorded user decision. A `Draft` plan with `Related: follow-up of CHG-NNN` suffices; small items MAY share one. List outcomes in `implementation.md`. Nothing stays pending in a closed folder.

After closure keep the folder as history and update current architecture, interface and usage documentation as needed, so later agents need not reconstruct the system from old records.
