(define (domain alfworld)
    (:requirements :adl)

    ; Begin types
    (:types
        agent location item receptacle rtype otype
    )
    ; End types

    ; Begin constants
    (:constants
        sinkbasintype microwavetype fridgetype - rtype
    )
    ; End constants

    ; Begin predicates
    (:predicates
        (agent-at ?a - agent ?l - location)
        (receptacle-at ?r - receptacle ?l - location)
        (in-receptacle ?i - item ?r - receptacle)
        (item-type ?i - item ?ot - otype)
        (receptacle-type ?r - receptacle ?rt - rtype)
        (can-contain ?rt - rtype ?ot - otype)

        (openable ?r - receptacle)
        (opened ?r - receptacle)
        (pickupable ?i - item)
        (loaded ?a - agent)
        (holds ?a - agent ?i - item)

        (cleanable ?i - item)
        (heatable ?i - item)
        (coolable ?i - item)
        (toggleable ?i - item)
        (clean ?i - item)
        (hot ?i - item)
        (cool ?i - item)
        (powered-on ?i - item)
        (toggled ?i - item)
    )
    ; End predicates

    ; Begin actions
    (:action GotoLocation
        :parameters (?a - agent ?from ?to - location ?r - receptacle)
        :precondition (and
            (agent-at ?a ?from)
            (receptacle-at ?r ?to)
            (not (= ?from ?to))
        )
        :effect (and
            (not (agent-at ?a ?from))
            (agent-at ?a ?to)
        )
    )

    (:action OpenObject
        :parameters (?a - agent ?l - location ?r - receptacle)
        :precondition (and
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (openable ?r)
            (not (opened ?r))
        )
        :effect (opened ?r)
    )

    (:action CloseObject
        :parameters (?a - agent ?l - location ?r - receptacle)
        :precondition (and
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (openable ?r)
            (opened ?r)
        )
        :effect (not (opened ?r))
    )

    (:action PickupObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (in-receptacle ?i ?r)
            (pickupable ?i)
            (not (loaded ?a))
            (or (not (openable ?r)) (opened ?r))
        )
        :effect (and
            (holds ?a ?i)
            (loaded ?a)
            (not (in-receptacle ?i ?r))
        )
    )

    (:action PutObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle
                     ?ot - otype ?rt - rtype)
        :precondition (and
            (holds ?a ?i)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (or (not (openable ?r)) (opened ?r))
            (item-type ?i ?ot)
            (receptacle-type ?r ?rt)
            (can-contain ?rt ?ot)
        )
        :effect (and
            (in-receptacle ?i ?r)
            (not (holds ?a ?i))
            (not (loaded ?a))
        )
    )

    (:action CleanObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (cleanable ?i)
            (receptacle-type ?r sinkbasintype)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (holds ?a ?i)
        )
        :effect (clean ?i)
    )

    (:action HeatObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (heatable ?i)
            (receptacle-type ?r microwavetype)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (holds ?a ?i)
        )
        :effect (and
            (hot ?i)
            (not (cool ?i))
        )
    )

    (:action CoolObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (coolable ?i)
            (receptacle-type ?r fridgetype)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (holds ?a ?i)
        )
        :effect (and
            (cool ?i)
            (not (hot ?i))
        )
    )

    (:action ToggleObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (toggleable ?i)
            (in-receptacle ?i ?r)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
        )
        :effect (and
            (when (powered-on ?i) (not (powered-on ?i)))
            (when (not (powered-on ?i)) (powered-on ?i))
            (toggled ?i)
        )
    )
    ; End actions
)
