; Command file for the template fighter.  Two attack buttons:
;   P = button a      K = button b
; Movement (walk / crouch / jump / guard / get-hit) comes from the engine's common states,
; so this file only defines the attack buttons and the attack transitions.
; Deliberately NOT included yet: far/close normals, forward/back-input normals, specials.

[Remap]
x = x
y = y
z = z
a = a
b = b
c = c
s = s

[Defaults]
command.time = 15
command.buffer.time = 3

; Direction holds. common.cmd leaves these blank, so every character must define them
; (walk / crouch / jump in the common states read them).
[Command]
name = "holdfwd"
command = /$F
time = 1
buffer.time = 1

[Command]
name = "holdback"
command = /$B
time = 1
buffer.time = 1

[Command]
name = "holdup"
command = /$U
time = 1
buffer.time = 1

[Command]
name = "holddown"
command = /$D
time = 1
buffer.time = 1

[Command]
name = "P"
command = a

[Command]
name = "K"
command = b

;===========================================================================
[Statedef -1]

;---------------------------------------------------------------------------
; Air normals
[State -1, Jump P]
type = ChangeState
value = 600
triggerall = command = "P"
trigger1 = statetype = A
trigger1 = ctrl

[State -1, Jump K]
type = ChangeState
value = 630
triggerall = command = "K"
trigger1 = statetype = A
trigger1 = ctrl

;---------------------------------------------------------------------------
; Crouching normals (P chains into K on hit)
[State -1, Crouch P]
type = ChangeState
value = 400
triggerall = command = "P"
triggerall = command = "holddown"
trigger1 = statetype = C
trigger1 = ctrl

[State -1, Crouch K]
type = ChangeState
value = 430
triggerall = command = "K"
triggerall = command = "holddown"
trigger1 = statetype = C
trigger1 = ctrl
trigger2 = stateno = 400
trigger2 = movecontact
trigger2 = time > 5

;---------------------------------------------------------------------------
; Standing normals (P chains into K on hit)
[State -1, Stand P]
type = ChangeState
value = 200
triggerall = command = "P"
triggerall = command != "holddown"
trigger1 = statetype = S
trigger1 = ctrl

[State -1, Stand K]
type = ChangeState
value = 230
triggerall = command = "K"
triggerall = command != "holddown"
trigger1 = statetype = S
trigger1 = ctrl
trigger2 = stateno = 200
trigger2 = movecontact
trigger2 = time > 6
