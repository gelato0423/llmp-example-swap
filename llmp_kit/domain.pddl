; ALFWorld domain（對齊文字版指令），支援 6 種題型
;   goto  ?from ?to   ->  go to <to>
;   open  ?r          ->  open <r>
;   close ?r          ->  close <r>
;   take  ?o ?r       ->  take <o> from <r>
;   move  ?o ?r       ->  move <o> to <r>
;   heat  ?o ?r       ->  heat <o> with <r>     （r 是微波爐，不需要先打開）
;   cool  ?o ?r       ->  cool <o> with <r>     （r 是冰箱，不需要先打開）
;   clean ?o ?r       ->  clean <o> with <r>    （r 是水槽）
;   use   ?o ?r       ->  use <o>               （開燈；燈 o 放在 r 上，人要在 r）
; accessible：容器「可以拿放東西」= 沒有門，或門已打開
; 前提條件依官方 alfred.pddl 的 HeatObject / CoolObject / CleanObject / ToggleObject
; 舊版（只有 goto/open/close/take/move）保留在 domain_simple.pddl
(define (domain alfworld-simple)
  (:requirements :strips :typing)
  (:types place object
          receptacle - place)
  (:constants middle - place)
  (:predicates
    (at ?p - place)                       ; 機器人在哪
    (in ?o - object ?r - receptacle)      ; 物品在哪個容器
    (holding ?o - object)                 ; 手上拿著
    (handempty)                           ; 手是空的
    (openable ?r - receptacle)            ; 容器有門
    (opened ?r - receptacle)              ; 門是開的
    (accessible ?r - receptacle)          ; 可以拿放東西
    (microwave ?r - receptacle)           ; r 是微波爐
    (fridge ?r - receptacle)              ; r 是冰箱
    (sinkbasin ?r - receptacle)           ; r 是水槽
    (toggleable ?o - object)              ; o 可以開關（檯燈）
    (hot ?o - object)                     ; 已加熱
    (cool ?o - object)                    ; 已冷卻
    (clean ?o - object)                   ; 已清洗
    (toggled ?o - object))                ; 已打開（燈）

  (:action goto
    :parameters (?from - place ?to - receptacle)
    :precondition (at ?from)
    :effect (and (at ?to) (not (at ?from))))

  (:action open
    :parameters (?r - receptacle)
    :precondition (and (at ?r) (openable ?r) (not (opened ?r)))
    :effect (and (opened ?r) (accessible ?r)))

  (:action close
    :parameters (?r - receptacle)
    :precondition (and (at ?r) (openable ?r) (opened ?r))
    :effect (and (not (opened ?r)) (not (accessible ?r))))

  (:action take
    :parameters (?o - object ?r - receptacle)
    :precondition (and (at ?r) (in ?o ?r) (accessible ?r) (handempty))
    :effect (and (holding ?o) (not (in ?o ?r)) (not (handempty))))

  (:action move
    :parameters (?o - object ?r - receptacle)
    :precondition (and (at ?r) (holding ?o) (accessible ?r))
    :effect (and (in ?o ?r) (handempty) (not (holding ?o))))

  (:action heat
    :parameters (?o - object ?r - receptacle)
    :precondition (and (at ?r) (holding ?o) (microwave ?r))
    :effect (and (hot ?o) (not (cool ?o))))

  (:action cool
    :parameters (?o - object ?r - receptacle)
    :precondition (and (at ?r) (holding ?o) (fridge ?r))
    :effect (and (cool ?o) (not (hot ?o))))

  (:action clean
    :parameters (?o - object ?r - receptacle)
    :precondition (and (at ?r) (holding ?o) (sinkbasin ?r))
    :effect (clean ?o))

  (:action use
    :parameters (?o - object ?r - receptacle)
    :precondition (and (at ?r) (in ?o ?r) (toggleable ?o))
    :effect (toggled ?o))
)
