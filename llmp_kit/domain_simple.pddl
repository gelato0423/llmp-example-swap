; 簡化版 ALFWorld domain（對齊文字版指令）
;   goto  ?from ?to   ->  go to <to>
;   open  ?r          ->  open <r>
;   close ?r          ->  close <r>
;   take  ?o ?r       ->  take <o> from <r>
;   move  ?o ?r       ->  move <o> to <r>
; accessible：容器「可以拿放東西」= 沒有門，或門已打開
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
    (accessible ?r - receptacle))         ; 可以拿放東西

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
)
