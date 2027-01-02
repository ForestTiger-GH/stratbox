# A Strategy Box host that outlives the window

**In the proposed system you can run Strategy Box as a host and connect from another computer.** Engine is the part of the application that accepts work, keeps its history and answers for it. Its decisions and history remain available without a Desktop coordinator, a Windows interface or a Qt runtime. Stratbox still performs the analytical calculation.

## Contents

1. Decide how long the work must live.
2. Connect two Windows installations.
3. Distinguish the host from its clients.

## 1. Decide how long the work must live

If you want one number now, a [direct Python call](../../01-Stratbox/03-Client-and-host-choices/01-Choosing-a-library-notebook-or-host.md) can suffice. For a local conversation and calculation while the application stays open, choose foreground work. Establish what the application saves and whether closing its last window ends the computation. For a job that must continue after you leave, choose an independent host and check its [undertaking to the user](../../../02-What/03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#1-who-answers).

Begin with an authorized workspace and a supported calculation. Ask who will answer if every client exits. Check that the selected service can retain the decision, supervise the work and permit inquiry for the time you need. The host can run on the same machine as a client. Its independent lifetime is what matters.

## 2. Connect two Windows installations

Take two compatible installations managed through AppDock. Designate North as the host and South as the Windows client. The [managed connection](../../../02-What/03-Engine/01-Execution-profiles/04-Windows-host-and-client-installations.md#1-two-installations) requires separate installations. Opening two windows on North cannot test this arrangement.

1. Establish that North serves the chosen workspace without an interactive window.
2. At South, select North. Check the user, workspace, task and destination with the responding application.
3. Submit the [quarterly calculation](../../01-Stratbox/01-Analytical-workflows/01-A-quarter-from-two-reports.md) once. Find North's acceptance of the original request. Close South after acceptance but before calculation starts.
4. Reconnect within the offered time. Find that same undertaking and its progress, request for input or outcome.

A calculation waiting for a user can remain accepted. If North cannot be reached, [inquire about the original request](../02-Connection-and-continuity/01-Returning-to-an-unanswered-request.md) when access returns. Running a local calculation at South is a separate choice.

## 3. Distinguish the host from its clients

The [host selection procedure](../../../03-How/03-Engine/01-Host-startup-and-attachment/01-Choosing-the-application-authority.md) also covers a Web-accessible host. That offer supports a [browser session](../02-Connection-and-continuity/02-A-browser-session-on-a-shared-host.md) and compatible Windows and Android clients. A managed Windows connection alone gives no assurance of either browser or phone access. Verify each offer and action.

AppDock can activate a role. Strategy Box decides whether the user may act in that workspace. An unattended machine client can have permission to request a calculation while lacking permission to send its result. [Check the specific grant](../../../03-How/03-Engine/02-Web-access-and-sessions/02-Checking-a-delegated-action.md) before relying on any of these arrangements.
