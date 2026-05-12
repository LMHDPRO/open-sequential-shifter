;  program:   ProgramaTorno
;
;            CAM: Fusion CAM 2701.1.27
;       Document: TornilloConFin v7
; Post Processor: Turning post for Tormach 8L with a PathPilot control.
;   Post version: 44210
;  Post modified: 2026-01-20 22:37:45
;           Date: 1542026 12:58:05
;
;== BE SURE TO PROPERLY SET THE G30 HOME POSITION FOR TOOL CHANGES ==
;== MOVE THE Z-AXIS TO A POSITION THAT CLEARS ALL TOOLS AND PRESS THE SET G30 BUTTON ==
;
; -- tool: 1     Quick Change Front Tool Post cycle time: 00:00:00
;        op: Profile Finishing1
;
; Total cycle time: 00:00:00
;
G7
G90 G18
G21
G54
G40

G30

; ==============================================================
;    Tool: 1
; Tooling: Quick Change Front Tool Post
;      Op: Profile Finishing1
;    Time: 00:00:00
;       Z: -40.87
N10 M0 (CHANGE TO T1 ON FRONT TOOL POST)
T0101
G95 G90 G18
G54
M8
G97 S2122 M3
G0 X30.
Z5.
G96 D5000 S200 M3
G0 Z0.614
X10.993
G1 X10.588 F1.
X7.76 Z-0.8
Z-40.335
X7.666 Z-40.87
X11.682
G0 X30.
Z5.
G97 S2122 M3

M9
M5
G30
M30
%
