(define (domain alfworld)

    (:requirements :strips :typing :adl)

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
        (item-in-receptacle ?i - item ?r - receptacle)
        (agent-holds ?a - agent ?i - item)
        (agent-loaded ?a - agent)

        (receptacle-openable ?r - receptacle)
        (receptacle-opened ?r - receptacle)
        (receptacle-type ?r - receptacle ?rt - rtype)
        (item-type ?i - item ?ot - otype)
        (can-contain ?rt - rtype ?ot - otype)

        (item-pickupable ?i - item)
        (item-cleanable ?i - item)
        (item-heatable ?i - item)
        (item-coolable ?i - item)
        (item-toggleable ?i - item)

        (item-clean ?i - item)
        (item-hot ?i - item)
        (item-cool ?i - item)
        (item-on ?i - item)
        (item-toggled ?i - item)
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
            (receptacle-openable ?r)
            (not (receptacle-opened ?r))
        )
        :effect (receptacle-opened ?r)
    )

    (:action CloseObject
        :parameters (?a - agent ?l - location ?r - receptacle)
        :precondition (and
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (receptacle-openable ?r)
            (receptacle-opened ?r)
        )
        :effect (not (receptacle-opened ?r))
    )

    (:action PickupObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (item-pickupable ?i)
            (item-in-receptacle ?i ?r)
            (not (agent-loaded ?a))
            (or
                (not (receptacle-openable ?r))
                (receptacle-opened ?r)
            )
        )
        :effect (and
            (agent-holds ?a ?i)
            (agent-loaded ?a)
            (not (item-in-receptacle ?i ?r))
        )
    )

    (:action PutObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle
                     ?ot - otype ?rt - rtype)
        :precondition (and
            (agent-holds ?a ?i)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (or
                (not (receptacle-openable ?r))
                (receptacle-opened ?r)
            )
            (item-type ?i ?ot)
            (receptacle-type ?r ?rt)
            (can-contain ?rt ?ot)
        )
        :effect (and
            (item-in-receptacle ?i ?r)
            (not (agent-holds ?a ?i))
            (not (agent-loaded ?a))
        )
    )

    (:action CleanObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (item-cleanable ?i)
            (receptacle-type ?r sinkbasintype)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (agent-holds ?a ?i)
        )
        :effect (item-clean ?i)
    )

    (:action HeatObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (item-heatable ?i)
            (receptacle-type ?r microwavetype)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (agent-holds ?a ?i)
        )
        :effect (and
            (item-hot ?i)
            (not (item-cool ?i))
        )
    )

    (:action CoolObject
        :parameters (?a - agent ?l - location ?r - receptacle ?i - item)
        :precondition (and
            (item-coolable ?i)
            (receptacle-type ?r fridgetype)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
            (agent-holds ?a ?i)
        )
        :effect (and
            (item-cool ?i)
            (not (item-hot ?i))
        )
    )

    (:action ToggleObject
        :parameters (?a - agent ?l - location ?i - item ?r - receptacle)
        :precondition (and
            (item-toggleable ?i)
            (item-in-receptacle ?i ?r)
            (agent-at ?a ?l)
            (receptacle-at ?r ?l)
        )
        :effect (and
            (when (item-on ?i) (not (item-on ?i)))
            (when (not (item-on ?i)) (item-on ?i))
            (item-toggled ?i)
        )
    )
    ; End actions

)
